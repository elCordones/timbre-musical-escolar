# 🎵 MANUAL D'ÚS: Timbre Musical de l'Escola
**Guia ràpida per al Claustre Docent**  
*Autor: David Cordones (2026) · Llicència CC BY-SA 4.0*

---

Aquest sistema permet programar de forma col·laborativa quina música sona pels altaveus de l'escola automàticament a les entrades, sortides i patis.

Per fer-lo funcionar, només cal seguir **2 senzills passos**:

---

## 📂 PAS 1: Afegir la Música a la Carpeta Compartida

Abans de programar una cançó, el fitxer d'àudio ha d'estar guardat dins de la carpeta de l'escola:

1. Des del vostre ordinador portàtil (connectat a la xarxa del centre), obriu l'Explorador d'Arxius i aneu a la carpeta compartida:
   * **A Windows:** Escriviu `\\timbre.local\TimbreMusical` (o premeu sobre la unitat de xarxa configurada).
   * **A Mac:** Aneu a Finder > *Connecta't al servidor* (`Cmd + K`) i escriviu `smb://timbre.local/TimbreMusical`.
2. **Arrossegueu el vostre fitxer `.mp3`** dins d'aquesta carpeta.

> ⚠️ **IMPORTANT - Recomanacions per al nom del fitxer:**
> * Feu servir **noms curts, clars i senzills**.
> * ✅ **BÉ:** `rocky.mp3`, `primavera_vivaldi.mp3`, `bon_dia.mp3`
> * ❌ **A EVITAR:** `01. Track 5 - Rocky (Remix Extended 2024).mp3`
> * *Nota: El sistema suporta accents i espais, però un nom net evita confusions al full de càlcul.*

---

## 📅 PAS 2: Programar l'Horari al Full de Càlcul

1. Obriu el **Google Sheets** de programació del timbre compartit amb el claustre.
2. Aneu a la pestanya **`Horaris`** i afegiu una fila o modifiqueu una existent:

| Columna | Què hi has de posar? | Exemple |
| :--- | :--- | :--- |
| **Hora** | L'hora exacta en format `HH:MM:SS` (o `HH:MM`). | `09:00:00` |
| **AUDIO** | **Trieu la cançó al menú desplegable.** *(Apareix sola!)* | `bon_dia.mp3` |
| **Durada (s)** | Quants segons voleu que duri la música abans d'abaixar el volum. | `90` *(1 minut i mig)* |
| **Fade (s)** | Segons de fosa per abaixar el volum suaument al final. | `5` |
| **DL / DT / DC / DJ / DV** | Marqueu la casella dels dies de la setmana que voleu que soni. | ☑️ `TRUE` |

> ⏱️ **Temps d'actualització:** El sistema comprova el full de càlcul **cada 60 segons**. Si feu un canvi d'última hora, espereu un minut abans de l'hora programada perquè s'apliqui.

---

## ❓ Preguntes Freqüents i Resolució de Dubtes

### 1. He afegit una cançó nova i no surt al menú desplegable!
El sistema triga aproximadament **1 minut** a escanejar la carpeta i comunicar a Google Sheets que hi ha una nova cançó. Si heu acabat d'enganxar el fitxer, espereu 60 segons i torneu a fer clic sobre la cel·la desplegable.

### 2. Què passa si s'apaga la llum o cau Internet?
* **Tall elèctric:** La Raspberry Pi està configurada per arrencar tota sola en tornar el corrent.
* **Sense Internet / Sense Wi-Fi:** El timbre continua funcionant perfectament perquè disposa d'una **memòria cau interna** que recorda els últims horaris programats.

### 3. Es pot programar una durada diferent per a cada dia?
Sí. Podeu tenir una fila per a les 09:00 dels Dilluns que duri 120 segons amb una cançó animada, i una altra fila a les 09:00 dels Divendres amb una altra cançó diferent. Només heu de marcar la casella del dia corresponent.
