<div align="center">
  <img src="docs/icon.svg" alt="Logo Timbre Musical Escolar" width="96" height="96">

  <h1>Timbre Musical Escolar · Open Source v2.4</h1>

  <p>
    <strong>Sistema de timbre i fil musical escolar automatitzat, autònom i col·laboratiu amb Raspberry Pi, Python i Google Sheets.</strong>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Versi%C3%B3-2.4-1e40af?style=flat-square" alt="Versió 2.4">
    <img src="https://img.shields.io/badge/Python-3.9%2B-0ea5e9?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+">
    <img src="https://img.shields.io/badge/Hardware-Raspberry%20Pi-c51a4a?style=flat-square&logo=raspberrypi&logoColor=white" alt="Raspberry Pi">
    <a href="LICENSE"><img src="https://img.shields.io/badge/Codi-AGPL%20v3-f97316?style=flat-square&logo=gnu&logoColor=white" alt="Llicència codi AGPL v3"></a>
    <a href="https://creativecommons.org/licenses/by-sa/4.0/"><img src="https://img.shields.io/badge/Continguts-CC%20BY--SA%204.0-64748b?style=flat-square&logo=creativecommons&logoColor=white" alt="CC BY-SA 4.0"></a>
  </p>

  <p>
    <a href="docs/MANUAL_D_US_PER_AL_CLAUSTRE.md"><strong>🎵 Manual d'ús per al claustre</strong></a>
    &nbsp;·&nbsp;
    <a href="docs/GUIA_TECNICA_INSTALACIO_v2.3.md"><strong>📘 Guia tècnica d'instal·lació</strong></a>
    &nbsp;·&nbsp;
    <a href="https://github.com/elCordones/timbre-musical-escolar/issues"><strong>🐛 Informar d'un error o millora</strong></a>
  </p>
</div>

---

## 📸 Visió general del sistema

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/overview-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/overview-light.png">
    <img src="docs/screenshots/overview-light.png" alt="Arquitectura del Timbre Musical Escolar v2.4: Claustre, Google Sheets, Apps Script, Raspberry Pi i megafonia" width="100%">
  </picture>
</p>

---

## 🎯 Què és i a qui s'adreça?

**Timbre Musical Escolar** substitueix les sirenes estridents tradicionals per fils musicals i cançons pedagògiques que acompanyen les entrades, patis i sortides de l'alumnat. Front als sistemes comercials tancats o costosos, ofereix una solució **de baix cost, 100 % autònoma, resilient fora de línia i col·laborativa per a tot el claustre**.

* **Destinataris:** Centres educatius d'Infantil, Primària i Secundària, coordinadors/es digitals i equips directius que volen gestionar la megafonia del centre des d'un simple full de **Google Sheets**.
* **Resiliència i privacitat:** No emmagatzema dades personals ni depèn de serveis de pagament. Si cau el Wi-Fi o la xarxa del centre, continua sonant puntualment gràcies a la memòria cau local (`horari_cache.csv`).

---

## ✨ Funcionalitats principals

* **Gestió col·laborativa al núvol (Google Sheets):** Qualsevol docent autoritzat pot actualitzar horaris i triar cançons des d'un desplegable sense tocar la Raspberry Pi ni cap consola tècnica.
* **Auto-conversió de formats en segon pla (v2.4):** Accepta cançons en `.mp3`, `.m4a`, `.aac`, `.wma`, `.flac`, `.aiff` i altres formats; `scheduler.py` les converteix automàticament a MP3 d'alta qualitat amb `ffmpeg` i disposa de reproductor de rescat (`ffplay`).
* **Desplegables sincronitzats automàticament:** En arrossegar un arxiu nou a la carpeta compartida en xarxa (Samba), el webhook de **Google Apps Script** ([`pont_segur_sheets.gs`](pont_segur_sheets.gs)) actualitza a l'instant la llista del full de càlcul.
* **Blindat davant talls de xarxa (`Offline Cache`):** Cada 60 segons sincronitza l'horari i desa una còpia local (`horari_cache.csv`) per garantir el funcionament continu sense internet.
* **Volum garantit i arrencada automàtica 24/7:** Força el volum analògic ALSA (jack 3.5 mm) al 100 % i s'executa com a servei del sistema (`systemd`) que es recupera sol després de qualsevol tall elèctric.

---

## 🚀 Guia ràpida d'ús (3 passos)

1. **Maquinari (Raspberry Pi):** Grava *Raspberry Pi OS Lite (64-bit)* en una MicroSD, connecta la placa a la xarxa del centre (Ethernet recomanat o Wi-Fi) i uneix la sortida **Jack 3.5 mm** a l'entrada auxiliar de l'amplificador de megafonia.
2. **Núvol (Google Sheets + Apps Script):** Importa [`PLANTILLA_GOOGLE_SHEETS_ESTRUCTURA.csv`](PLANTILLA_GOOGLE_SHEETS_ESTRUCTURA.csv) a Google Sheets, publica l'horari en format CSV i desplega [`pont_segur_sheets.gs`](pont_segur_sheets.gs) seguint la [**Guia Tècnica d'Instal·lació**](docs/GUIA_TECNICA_INSTALACIO_v2.3.md).
3. **Controlador (`systemd`):** Copia [`scheduler.py`](scheduler.py) a `/home/pi/timbre_musical/scheduler.py`, configura-hi els enllaços del centre, activa el servei `systemd` i comparteix el [**Manual d'ús per al claustre**](docs/MANUAL_D_US_PER_AL_CLAUSTRE.md).

---

<details>
<summary><strong>🧱 Arquitectura tècnica, fitxers del repositori i requisits de maquinari</strong></summary>

### Contingut del repositori

| Fitxer / Carpeta | Descripció |
| :--- | :--- |
| 📘 [**`docs/GUIA_TECNICA_INSTALACIO_v2.3.md`**](docs/GUIA_TECNICA_INSTALACIO_v2.3.md) | Guia mestra pas a pas (v2.4) per configurar Raspberry Pi, Samba, àudio ALSA, Google Sheets i `systemd`. |
| 🎵 [**`docs/MANUAL_D_US_PER_AL_CLAUSTRE.md`**](docs/MANUAL_D_US_PER_AL_CLAUSTRE.md) | Manual pràctic docent llest per compartir amb el claustre. |
| 🐍 [**`scheduler.py`**](scheduler.py) | Controlador en Python (v2.4) amb sincronització CSV, cache offline, auto-conversió `ffmpeg` i reproducció ALSA. |
| ⚡ [**`pont_segur_sheets.gs`**](pont_segur_sheets.gs) | Script de Google Apps Script per actualitzar els desplegables del full de càlcul. |
| 📊 [**`PLANTILLA_GOOGLE_SHEETS_ESTRUCTURA.csv`**](PLANTILLA_GOOGLE_SHEETS_ESTRUCTURA.csv) | Plantilla CSV per crear la graella d'horaris a Google Sheets. |
| 💬 [**`MISSATGE_TELEGRAM_DISTRIBUCIO.md`**](MISSATGE_TELEGRAM_DISTRIBUCIO.md) | Plantilla de comunicació per difondre el projecte a altres centres. |
| ⚖️ [**`LICENSE`**](LICENSE) | Text complet de la llicència GNU AGPL v3. |

### Requisits mínims de maquinari
* **Raspberry Pi:** Model 3, 4 o Zero 2W amb font d'alimentació oficial estable (5 V).
* **MicroSD:** 8 GB o superior (Classe 10 / A1).
* **Àudio i xarxa:** Cable Jack 3.5 mm (o Jack a RCA) cap a la megafonia i connexió Ethernet RJ45 (recomanada) o Wi-Fi.

</details>

---

## 📄 Llicència i autoria

© **David Cordones · 2026**

* **Codi font (Python i Apps Script):** Llicenciat sota [**GNU AGPL v3**](LICENSE).
* **Guies, manuals i documentació:** Llicenciats sota [**Creative Commons BY-SA 4.0**](https://creativecommons.org/licenses/by-sa/4.0/).
