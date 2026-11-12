# 💬 Mensaje Modelo para el Grupo de Telegram (Español)

Puedes copiar y pegar directamente este mensaje en el grupo de Telegram:

---

👋 **¡Hola a toda la comunidad!**

Como varios compañeros y compañeras mostrasteis interés en replicar el **Timbre Musical Escolar automatizado con Raspberry Pi y Google Sheets**, he ordenado y publicado todo el proyecto en un **repositorio abierto (Open Source)** en GitHub listo para cualquier centro educativo:

📦 **¿Qué encontraréis en el kit?**
1. 📘 **Guía Técnica de Instalación paso a paso (v2.3):** Desde la tarjeta MicroSD, la conexión de audio a la megafonía del colegio, la carpeta compartida en red (Samba), hasta el servicio autónomo que arranca solo si se va la luz (`systemd`).
2. 🎵 **Manual de uso para el Claustro:** Una plantilla sencilla en 2 pasos para que el profesorado sepa cómo arrastrar canciones y seleccionarlas desde menús desplegables.
3. 🐍 **Código controlador en Python (`scheduler.py`):** Con memoria caché *offline* (si se cae internet o la Wi-Fi del centro, el timbre no falla y sigue sonando con el último horario programado).
4. ⚡ **Google Apps Script (`pont_segur_sheets.gs`):** El puente que actualiza automáticamente el menú desplegable de canciones de Google Sheets en cuanto alguien añade un MP3 nuevo a la carpeta.
5. 📊 **Estructura y plantilla de la hoja de horarios** lista para copiar y ponerla en marcha en 5 minutos.

Todo el código y los manuales se han liberado bajo licencias libres (AGPLv3 para el código y CC BY-SA 4.0 para la documentación) para la comunidad educativa.

🔗 **Podéis acceder al repositorio y descargarlo todo aquí:**
👉 **https://github.com/elCordones/timbre-musical-escolar**

Si alguien se anima a montarlo en su centro y le surge cualquier duda técnica con la Raspberry Pi o la configuración de Google Sheets, ¡preguntad por aquí y os echo una mano encantado! 🚀🔔🎶
