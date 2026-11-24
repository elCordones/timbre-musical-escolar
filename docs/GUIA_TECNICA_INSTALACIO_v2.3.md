# 🔔 GUIA TÈCNICA: Timbre Musical Escolar amb Raspberry Pi (v2.4)
**Sistema d'Àudio i Megafonia Escolar Automatitzat i Col·laboratiu al Núvol (amb Auto-conversió MP3/FFmpeg)**  
**Autor:** David Cordones (2026)  
**Llicència de codi:** AGPL v3 · **Documentació:** Creative Commons CC BY-SA 4.0  

---

## 🎯 Objectiu del Projecte

Substituir la tradicional sirena estrident del centre escolar per cançons i peces musicals (MP3) que sonin automàticament a través del sistema de megafonia existent.

El sistema és:
1. **Col·laboratiu i sense manteniment diari pel coordinador TIC:** Els docents programen la música des d'un simple full de **Google Sheets** compartit amb desplegables automàtics.
2. **Senzill de gestionar:** Les cançons s'afegeixen arrossegant fitxers MP3 a una carpeta de xarxa compartida (**Samba**).
3. **Resistent a fallades (Offline Mode):** Si cau la connexió a Internet o la Wi-Fi del centre, la Raspberry Pi continua sonant gràcies a la seva **memòria cau local** (`horari_cache.csv`).
4. **Segur i autònom:** Arrenca sol davant talls de llum (`systemd`) i no requereix pantalla ni teclat (execució *headless*).

```
                      +---------------------------------------+
                      |       DOCENTS / CLAUSTRE              |
                      +-------------------+-------------------+
                                          |
                   Arrosseguen MP3        |  Tria cançons a desplegables
                   per xarxa local        |  i horaris al núvol
                          |               v
                          |     +-------------------------+
                          |     |      Google Sheets      |
                          |     |  (Full Horaris al núvol)|
                          |     +------------+------------+
                          v                  |
                 +-----------------+         | Publica CSV
                 |  Carpeta Samba  |         | (cada 60 segons)
                 | (Xarxa Local)   |         v
                 +--------+--------+  +---------------+
                          |           | Google Apps   | (Sincronitza desplegables
                          v           | Script Webhook|  quan hi ha nous MP3)
                 +--------------------+---------------+---+
                 |           Raspberry Pi                 |
                 |     (Controlador: scheduler.py)        |
                 +--------------------+-------------------+
                                      |
                           Sortida Jack 3.5mm (Àudio)
                                      v
                 +----------------------------------------+
                 |    Amplificador / Megafonia del Centre |
                 +----------------------------------------+
```

---

## 🧰 Requisits de Maquinari i Xarxa

* **Raspberry Pi:** Model 3B, 3B+, 4B o Raspberry Pi Zero 2W.
* **Targeta MicroSD:** 8 GB o superior (Classe 10 o A1).
* **Font d'alimentació:** Font oficial (5V / 2.5A o 3A segons el model).
* **Connexió d'àudio:** Cable Jack 3.5 mm mascle a mascle (o Jack a RCA) connectat des de la sortida de la Raspberry Pi a l'entrada auxiliar (`AUX / LINE IN`) de l'amplificador de megafonia de l'escola.
* **Connexió de xarxa:** Cable Ethernet RJ45 recomanat (o Wi-Fi del centre amb IP assignada).
* **Compte de Google:** Per allotjar el Google Sheets institucional.

---

## FASE 1: Preparació de la Targeta MicroSD

1. Descarrega i instal·la l'eina oficial **[Raspberry Pi Imager](https://www.raspberrypi.com/software/)**.
2. Introdueix la MicroSD al teu ordinador.
3. Al Raspberry Pi Imager:
   * **Dispositiu:** Tria el teu model de Raspberry Pi.
   * **Sistema Operatiu:** `Raspberry Pi OS (other)` > **`Raspberry Pi OS Lite (64-bit)`** (sense entorn gràfic per a màxima estabilitat i velocitat).
   * **Configuració avançada (icona d'engranatge o Ctrl+Shift+X):**
     * **Nom de l'equip (hostname):** `timbre` (serà accessible com `timbre.local`).
     * **Usuari:** `pi` (o el nom que trieu, com `timbre`).
     * **Contrasenya:** Establiu una contrasenya segura per al centre.
     * **Activar SSH:** Sí, amb autenticació per contrasenya.
     * **Wi-Fi (opcional):** Indiqueu el nom de la xarxa i clau si no feu servir cable.
     * **Zona horària:** `Europe/Madrid`.
4. Premeu **Escriure** (*Write*).

---

## FASE 2: Configuració Inicial a la Raspberry Pi (Terminal)

Connecteu la MicroSD, el cable de xarxa i l'alimentació a la Raspberry Pi.

1. Connecteu-vos per SSH des del vostre ordinador (PowerShell a Windows o Terminal a Mac/Linux):
   ```bash
   ssh pi@timbre.local
   # (O bé utilitzant la IP de la Raspberry Pi: ssh pi@192.168.1.X)
   ```
2. Actualitzeu el sistema i instal·leu els paquets necessaris (incloent `ffmpeg` per a conversió automàtica de formats):
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo apt install -y python3-pandas python3-requests python3-pygame samba samba-common-bin alsa-utils ffmpeg
   ```
3. Assegureu-vos que la sortida d'àudio per defecte és el connector analògic (Jack 3.5mm):
   ```bash
   sudo raspi-config
   ```
   * Aneu a: `System Options` > `Audio` > Seleccioneu `Headphones` / `bcm2835 Headphones`.
   * Sortiu i executeu per posar el volum analògic al màxim (100%):
     ```bash
     amixer -c 0 sset Headphones 100% unmute || amixer -c 0 sset PCM 100% unmute
     ```

---

## FASE 3: Carpeta Compartida en Xarxa (Samba)

Això permetrà als docents arrossegar cançons MP3 directament des de l'Explorador d'Arxius de Windows o el Finder de Mac:

1. Creeu la carpeta del timbre i atorgueu permisos:
   ```bash
   mkdir -p /home/pi/timbre_musical
   chmod 777 /home/pi/timbre_musical
   ```
2. Editeu la configuració de Samba:
   ```bash
   sudo nano /etc/samba/smb.conf
   ```
3. Aneu fins al final del fitxer i afegiu aquest bloc:
   ```ini
   [TimbreMusical]
      path = /home/pi/timbre_musical
      writeable = yes
      browseable = yes
      create mask = 0777
      directory mask = 0777
      public = no
   ```
4. Guardeu (`Ctrl + O`, `Enter`) i sortiu (`Ctrl + X`).
5. Establiu la contrasenya d'accés de xarxa per a l'usuari `pi`:
   ```bash
   sudo smbpasswd -a pi
   ```
   *(Poseu la contrasenya que vulgueu compartir amb els docents que gestionin la música).*
6. Reinicieu el servei Samba:
   ```bash
   sudo systemctl restart smbd
   ```

> 💡 **Comprovació des de Windows:** Premeu `Win + R` i escriviu `\\timbre.local\TimbreMusical` (o `\\IP_DE_LA_RASPBERRY\TimbreMusical`). Introduïu l'usuari `pi` i la contrasenya configurada.

---

## FASE 4: Configuració de Google Sheets (El Cervell al Núvol)

1. Creeu un nou full de càlcul a Google Drive (anomeneu-lo, per exemple, `🔔 Programador Timbre Musical`).
2. Creeu **2 pestanyes** a la part inferior:
   * **Pestanya 1: `Horaris`**
     A la primera fila (capçalera) poseu exactament aquestes 10 columnes:
     `Hora` | `AUDIO` | `Durada (s)` | `Fade (s)` | `DL` | `DT` | `DC` | `DJ` | `DV` | `DS/DG`
   * **Pestanya 2: `Llista_Musica`**
     Deixeu-la completament en blanc (aquí el sistema escriurà automàticament els noms dels fitxers MP3).
3. **Publicació del CSV al web:**
   * Aneu a: **Fitxer** > **Comparteix** > **Publica al web**.
   * A l'apartat *Enllaç*, seleccioneu la pestanya **`Horaris`** (no tot el document).
   * Al menú desplegable del format, trieu **Valors separats per comes (.csv)**.
   * Feu clic a **Publica** i copieu l'enllaç generat.

---

## FASE 5: Google Apps Script (Sincronització Automàtica de Cançons)

Aquest pas fa que cada vegada que un docent afegeix un fitxer MP3 a la carpeta de xarxa, el full de càlcul actualitzi automàticament el desplegable de la columna `AUDIO`:

1. Al vostre Google Sheets, aneu al menú superior: **Extensions** > **Apps Script**.
2. Esborreu el codi buit i enganxeu el contingut de [`pont_segur_sheets.gs`](../pont_segur_sheets.gs).
3. Modifiqueu els dos paràmetres de configuració:
   * `ID_FULL`: L'identificador que apareix a la URL del vostre full (`https://docs.google.com/spreadsheets/d/AQUEST_ES_EL_VOSTRE_ID/edit`).
   * `TOKEN_SECRET`: Una contrasenya inventada (ex: `Timbre_Institut_2026_Clau`).
4. Feu clic a **Desplega** (botó blau a dalt a la dreta) > **Nou desplegament**.
   * **Tipus:** *Aplicació web*.
   * **Executa com a:** *Jo* (el vostre compte de Google).
   * **Qui té accés:** *Qualsevol usuari* (*Anyone*).
   * Premeu **Desplega**, autoritzeu els permisos del vostre compte i **copieu la URL de l'aplicació web generada** (acaba en `/exec`).

---

## FASE 6: Configuració del Controlador Python a la Raspberry Pi

1. Copieu el fitxer [`scheduler.py`](../scheduler.py) a la carpeta `/home/pi/timbre_musical/scheduler.py` de la Raspberry Pi.
2. Obriu el fitxer per editar la configuració:
   ```bash
   nano /home/pi/timbre_musical/scheduler.py
   ```
3. Ompliu les 4 variables principals del començament:
   ```python
   URL_CSV = "ENGANXEU_AQUI_L_ENLLAC_CSV_PUBLICAT_A_LA_FASE_4"
   URL_WEBHOOK_LLISTA = "ENGANXEU_AQUI_LA_URL_DEL_WEBHOOK_APPS_SCRIPT_DE_LA_FASE_5"
   TOKEN_SECRET_LLISTA = "EL_MATEIX_TOKEN_SECRET_QUE_HEU_POSAT_A_L_APPS_SCRIPT"
   CARPETA_MUSICA = "/home/pi/timbre_musical"
   ```
4. Guardeu (`Ctrl + O`, `Enter`) i sortiu (`Ctrl + X`).

---

## FASE 7: Automatització de l'Arrencada amb Systemd

Perquè el timbre arrenqui automàticament en engegar la Raspberry Pi i es reiniciï sol davant qualsevol tall de corrent elèctric:

1. Creeu el fitxer del servei:
   ```bash
   sudo nano /etc/systemd/system/timbre.service
   ```
2. Enganxeu la següent configuració:
   ```ini
   [Unit]
   Description=Timbre Musical Escolar Autonom
   After=network.target sound.target

   [Service]
   Type=simple
   User=pi
   WorkingDirectory=/home/pi/timbre_musical
   ExecStart=/usr/bin/python3 /home/pi/timbre_musical/scheduler.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```
3. Guardeu i sortiu.
4. Activeu i arrenqueu el servei:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable timbre.service
   sudo systemctl start timbre.service
   ```

---

## 🛠️ Diagnòstic, Proves i Resolució d'Incidències

* **Comprovar si el servei està en marxa:**
  ```bash
  sudo systemctl status timbre.service
  ```
  *(Hauríeu de veure `Active: active (running)` en color verd).*

* **Veure què fa el timbre en temps real (registre en viu):**
  ```bash
  journalctl -u timbre.service -f
  ```
  *(O bé consultar el fitxer `timbre.log` creat a la carpeta compartida).*

* **Verificar l'hora de la Raspberry Pi:**
  ```bash
  date
  ```
  *(Molt important: l'hora del sistema ha d'estar sincronitzada amb la del col·legi per internet via NTP).*

* **Fer sonar una cançó de prova directament des de la terminal:**
  ```bash
  aplay /usr/share/sounds/alsa/Front_Center.wav
  ```

---

## 📄 Llicència i Autoria

* **Autor:** David Cordones (2026).
* **Llicència de programari:** Codi alliberat sota llicència **GNU Affero General Public License v3.0 (AGPL v3)**.
* **Llicència de documentació:** Contingut protegit sota **Creative Commons Reconeixement-CompartirIgual 4.0 Internacional (CC BY-SA 4.0)**.
