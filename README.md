# 🔔 Timbre Musical Escolar (Open Source v2.4)

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)
[![Documentation: CC BY-SA 4.0](https://img.shields.io/badge/Docs-CC_BY--SA_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![Python](https://img.shields.io/badge/Python-3.9+-yellow.svg)](https://www.python.org/)
[![Hardware: Raspberry Pi](https://img.shields.io/badge/Hardware-Raspberry_Pi-c51a4a.svg)](https://www.raspberrypi.com/)
[![Config: Google Sheets](https://img.shields.io/badge/Config-Google_Sheets-34a853.svg)](https://www.google.com/sheets/about/)

**Sistema d'Àudio i Megafonia Escolar Automatitzat i Col·laboratiu amb Raspberry Pi i Google Sheets**  
*Desenvolupat per:* **David Cordones (2026)**  
*Repositori oficial:* [https://github.com/elCordones/timbre-musical-escolar](https://github.com/elCordones/timbre-musical-escolar)

---

## 📖 Què és aquest projecte?

Aquest projecte neix de la necessitat de substituir les tradicionals sirenes estridents escolars per fils musicals i cançons pedagògiques que acompanyin les entrades, patis i sortides de l'alumnat. 

Els sistemes comercials de megafonia solen requerir llicències costoses, ordinadors dedicats encesos contínuament o programari tancat de manteniment complex. Aquest sistema resol el problema amb una solució **de baix cost, 100% autònoma, resilient i col·laborativa per a tot el claustre**.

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

## ✨ Funcionalitats Clau

* **Col·laboratiu al Núvol:** Qualsevol mestre o docent responsable pot canviar les músiques i els horaris des d'un simple full de **Google Sheets**, sense necessitat d'entrar a cap servidor ni configurar res tècnic.
* **Auto-conversió de formats (v2.4):** Admet cançons en qualsevol format (`.m4a`, `.aac`, `.wma`, `.flac`, `.aiff`, etc.). El sistema les converteix automàticament a MP3 d'alta qualitat en segon pla mitjançant `ffmpeg` i compta amb reproductor de rescat (`ffplay`) davant formats no estàndard.
* **Desplegables Automàtics:** En arrossegar un arxiu d'àudio a la carpeta compartida en xarxa, un webhook de **Google Apps Script** actualitza automàticament el desplegable de cançons del full de càlcul.
* **Blindat davant de fallades (Offline Cache):** Si cau la connexió a Internet o el Wi-Fi del centre, el timbre continua sonant segons l'últim horari conegut gràcies a la memòria cau local (`horari_cache.csv`).
* **Volum màxim garantit:** Forçat automàtic del volum analògic ALSA (jack 3.5mm) al 100% per garantir que la megafonia soni amb claredat.
* **Autònom i resilient:** Arrencada automàtica en segon pla com a servei del sistema (`systemd`) davant de qualsevol tall elèctric.

---

## 📦 Contingut del Repositori

| Fitxer / Carpeta | Descripció |
| :--- | :--- |
| 📘 [**`docs/GUIA_TECNICA_INSTALACIO_v2.3.md`**](docs/GUIA_TECNICA_INSTALACIO_v2.3.md) | **La guia mestra pas a pas (v2.4)** per preparar la Raspberry Pi, el servei Samba, el so, el full de càlcul i el servei `systemd`. |
| 🎵 [**`docs/MANUAL_D_US_PER_AL_CLAUSTRE.md`**](docs/MANUAL_D_US_PER_AL_CLAUSTRE.md) | **Manual d'usuari docent llest per imprimir o compartir** amb els mestres de l'escola perquè sàpiguen com arrossegar música i programar l'horari. |
| 🐍 [**`scheduler.py`**](scheduler.py) | **Codi controlador en Python (v2.4)** llest per copiar a la Raspberry Pi, amb comentaris clars de configuració i conversió automàtica. |
| ⚡ [**`pont_segur_sheets.gs`**](pont_segur_sheets.gs) | **Script de Google Apps Script** per sincronitzar automàticament la llista de fitxers d'àudio amb el menú desplegable del full de càlcul. |
| 📊 [**`PLANTILLA_GOOGLE_SHEETS_ESTRUCTURA.csv`**](PLANTILLA_GOOGLE_SHEETS_ESTRUCTURA.csv) | Estructura model en CSV per crear o importar la taula d'horaris a Google Sheets en pocs segons. |
| ⚖️ [**`LICENSE`**](LICENSE) | Llicència lliure GNU AGPL v3. |

---

## 🚀 Començar en 3 Passos

1. **Hardware:** Grava una targeta MicroSD amb *Raspberry Pi OS Lite (64-bit)*, connecta-la a la xarxa del centre i a l'entrada auxiliar de megafonia.
2. **Núvol:** Fes una còpia de la plantilla d'horaris a Google Sheets i activa el Google Apps Script seguint la [Guia Tècnica d'Instal·lació](docs/GUIA_TECNICA_INSTALACIO_v2.3.md).
3. **Controlador:** Copia el codi `scheduler.py` a `/home/pi/timbre_musical/scheduler.py`, posa-hi els teus enllaços i activa el servei `systemd`.

---

## 📄 Requisits de Maquinari Mínim

* **Raspberry Pi:** Model 3, 4 o Zero 2W.
* **Targeta MicroSD:** 8 GB o superior (Classe 10 / A1).
* **Font d'alimentació:** Font oficial (5V estable).
* **Cable d'àudio:** Jack 3.5mm mascle a mascle o Jack a RCA connectat a l'amplificador de megafonia existent.
* **Connexió de xarxa:** Cable Ethernet RJ45 recomanat o Wi-Fi del centre.

---

## ⚖️ Llicència i Autoria

Aquest projecte s'ha desenvolupat i alliberat com a recurs educatiu obert per a la comunitat docent:
* **Codi font (Python i Apps Script):** Llicència [GNU AGPL v3](LICENSE).
* **Guies i documentació:** Llicència [Creative Commons Reconeixement-CompartirIgual 4.0 Internacional (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/).

*Autoria:* **David Cordones (2026)**
