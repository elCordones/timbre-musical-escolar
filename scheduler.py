#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
TIMBRE MUSICAL ESCOLAR - CONTROLADOR PRINCIPAL (scheduler_plantilla.py v2.4)
=============================================================================
Autor: David Cordones (2026)
Llicència de codi: AGPL v3 (Projecte de codi lliure educatiu)
-----------------------------------------------------------------------------
Característiques principals:
- Sincronització periòdica d'horaris des de Google Sheets (publicat en CSV).
- Sincronització automàtica del desplegable de cançons cap al full de càlcul
  mitjançant Google Apps Script (Webhook segur amb Token).
- Auto-conversió contínua de formats: si es pugen fitxers .m4a, .aac, .wma,
  .flac, etc., es converteixen automàticament a MP3 d'alta qualitat (LAME VBR).
- Reproductor de rescat (ffplay) en cas de trobar qualsevol format aliè a pygame.
- Memòria cau local 'offline' (horari_cache.csv): si cau Internet o la Wi-Fi,
  el timbre escolar continua sonant amb l'últim horari conegut.
- Forçat automàtic del volum analògic ALSA (jack 3.5mm) al 100%.
- Reproducció asíncrona per no bloquejar el rellotge del sistema.
- Registre d'esdeveniments diaris al fitxer timbre.log.
=============================================================================
"""

import os
import io
import sys
import time
import signal
import datetime
import threading
import unicodedata
import subprocess
import requests
import pandas as pd
import pygame

# Gestió de tancament net i instantani
signal.signal(signal.SIGTERM, lambda s, f: os._exit(0))
signal.signal(signal.SIGINT, lambda s, f: os._exit(0))

# =============================================================================
# ⚙️ CONFIGURACIÓ DEL CENTRE ESCOLAR (PERSONALITZA AQUESTS 4 VALORS)
# =============================================================================

# 1. Enllaç CSV públic del vostre Google Sheets (Fitxer > Comparteix > Publica al web > pestanya Horaris en format CSV)
URL_CSV = "https://docs.google.com/spreadsheets/d/e/EL_VOSTRE_ID_DE_PUBLICACIO/pub?gid=0&single=true&output=csv"

# 2. Enllaç de l'aplicació web de Google Apps Script (pont_segur_sheets.gs)
URL_WEBHOOK_LLISTA = "https://script.google.com/macros/s/EL_VOSTRE_ID_DEL_WEBHOOK/exec"

# 3. Contrasenya o Token secret (ha de coincidir exactament amb el definit a pont_segur_sheets.gs)
TOKEN_SECRET_LLISTA = "EL_VOSTRE_TOKEN_SECRET_AQUI"

# 4. Carpeta local de la Raspberry Pi on es guarden les cançons MP3
# Recomanat per defecte: /home/pi/timbre_musical (o /home/timbre/timbre_musical)
CARPETA_MUSICA = "/home/pi/timbre_musical"

# =============================================================================
# PARÀMETRES INTERNS DEL SISTEMA
# =============================================================================
FITXER_CACHE = os.path.join(CARPETA_MUSICA, "horari_cache.csv")
FITXER_LOG = os.path.join(CARPETA_MUSICA, "timbre.log")
INTERVAL_ACTUALITZACIO = 60  # Segons entre consultes a Google Sheets
EXTENSIONS_AUDIO = (".mp3", ".wav", ".ogg")
FORMATS_AUTO_CONVERSIO = (".m4a", ".aac", ".wma", ".flac", ".aiff", ".m4p")
# =============================================================================

# Redirecció de sortida a terminal i fitxer local timbre.log
class Logger(object):
    def __init__(self):
        self.terminal = sys.stdout
        try:
            self.log = open(FITXER_LOG, "a", encoding="utf-8")
        except:
            self.log = None

    def write(self, message):
        try:
            self.terminal.write(message)
            self.terminal.flush()
        except: pass
        if self.log:
            try:
                self.log.write(message)
                self.log.flush()
            except: pass

    def flush(self):
        try: self.terminal.flush()
        except: pass
        if self.log:
            try: self.log.flush()
            except: pass

sys.stdout = Logger()
sys.stderr = sys.stdout

def log_event(msg):
    ara = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ara}] {msg}")

# Assegurar volum màxim al connector analògic Jack 3.5mm de la Raspberry Pi (totes les targetes i controls)
try:
    for card in ['0', '1']:
        for control in ['Headphone', 'PCM', 'Master']:
            subprocess.run(['amixer', '-c', card, 'sset', control, '100%'], capture_output=True)
            subprocess.run(['amixer', '-c', card, 'sset', control, 'unmute'], capture_output=True)
except Exception as e_vol:
    log_event(f"Avís configurant volum ALSA: {e_vol}")

try:
    pygame.mixer.init()
    log_event(f"Subsistema àudio inicialitzat: {pygame.mixer.get_init()}")
except Exception as e:
    log_event(f"Error inicialitzant àudio (pygame.mixer): {e}")

# Comprovació d'eines multimèdia auxiliars
import shutil
if shutil.which("ffmpeg"):
    log_event("Suport d'eines multimèdia detectat: ffmpeg i ffplay disponibles.")
else:
    log_event("Avís: ffmpeg no detectat. Es recomana instal·lar-lo amb: sudo apt install ffmpeg")

def auto_convertir_formats():
    """
    Escaneja la carpeta de música de forma contínua en cada cicle.
    Si algun docent puja fitxers en formats no natius (.m4a, .aac, .wma, .flac...),
    els converteix automàticament a MP3 d'alta qualitat (LAME VBR q:2)
    i retira el fitxer original per mantenir la biblioteca neta i evitar errors.
    """
    if not shutil.which("ffmpeg") or not os.path.isdir(CARPETA_MUSICA):
        return
    try:
        for arrel, _, fitxers in os.walk(CARPETA_MUSICA):
            for f in fitxers:
                if not f.startswith(".") and f.lower().endswith(FORMATS_AUTO_CONVERSIO):
                    ruta_orig = os.path.join(arrel, f)
                    base = os.path.splitext(ruta_orig)[0]
                    ruta_mp3 = f"{base}.mp3"
                    if not os.path.exists(ruta_mp3):
                        log_event(f"Format no nadiu detectat: '{f}'. Convertint automàticament a MP3...")
                        res_conv = subprocess.run([
                            "ffmpeg", "-y", "-i", ruta_orig,
                            "-codec:a", "libmp3lame", "-qscale:a", "2",
                            ruta_mp3
                        ], capture_output=True)
                        if res_conv.returncode == 0:
                            log_event(f"Conversió automàtica completada amb èxit: {os.path.basename(ruta_mp3)}")
                            try: os.remove(ruta_orig)
                            except Exception as e_rm: log_event(f"Avís retirant original: {e_rm}")
                        else:
                            log_event(f"Error convertint {f}: {res_conv.stderr.decode('utf-8', errors='ignore')[:100]}")
                    else:
                        # Si el MP3 ja existeix, retirem l'original per no duplicar al desplegable
                        try: os.remove(ruta_orig)
                        except: pass
    except Exception as e_conv:
        log_event(f"Avís en procés de conversió automàtica: {e_conv}")

def llistar_cancons_locals():
    """Retorna la llista ordenada de tots els fitxers d'àudio vàlids de la carpeta."""
    auto_convertir_formats()
    cancons = set()
    if os.path.isdir(CARPETA_MUSICA):
        for arrel, _, fitxers in os.walk(CARPETA_MUSICA):
            for f in fitxers:
                if not f.startswith(".") and f.lower().endswith(EXTENSIONS_AUDIO):
                    cancons.add(unicodedata.normalize("NFC", f))
    return sorted(list(cancons), key=lambda x: x.lower())

def sincronitzar_llista_cancons(cancons):
    """Envia la llista d'arxius locals a Google Sheets per actualitzar els desplegables."""
    if not URL_WEBHOOK_LLISTA or "EL_VOSTRE_ID_DEL_WEBHOOK" in URL_WEBHOOK_LLISTA:
        return
    try:
        payload = {
            "token": TOKEN_SECRET_LLISTA,
            "cancons": cancons
        }
        res = requests.post(URL_WEBHOOK_LLISTA, json=payload, timeout=10)
        if res.status_code == 200:
            log_event(f"Sincronització de desplegables OK: {len(cancons)} cançons registrades a Google Sheets.")
        else:
            log_event(f"Avís sincronitzant desplegable (HTTP {res.status_code}): {res.text}")
    except Exception as e:
        log_event(f"Error sincronitzant llista de cançons amb Google Sheets: {e}")

def normalitzar_hora(valor):
    """Normalitza cadenes d'hora com 9:00, 09:00 o decimals d'Excel a format HH:MM:SS."""
    if pd.isna(valor):
        return ""
    v = str(valor).strip()
    try:
        val_float = float(v)
        if 0.0 <= val_float <= 1.0:
            total_seg = int(round(val_float * 86400))
            h = (total_seg // 3600) % 24
            m = (total_seg % 3600) // 60
            s = total_seg % 60
            return f"{h:02d}:{m:02d}:{s:02d}"
    except (ValueError, TypeError):
        pass

    parts = v.split(":")
    try:
        if len(parts) == 3:
            h = int(parts[0])
            m = int(parts[1])
            s = int(float(parts[2]))
            return f"{h:02d}:{m:02d}:{s:02d}"
        elif len(parts) == 2:
            h = int(parts[0])
            m = int(parts[1])
            return f"{h:02d}:{m:02d}:00"
    except (ValueError, TypeError):
        pass
    return v

def es_dia_actiu(valor):
    """Interpreta múltiples maneres d'activar un dia (TRUE, 1, SI, SÍ, X, etc.)."""
    if pd.isna(valor):
        return False
    v = str(valor).strip().upper()
    return v in ("TRUE", "1", "SI", "SÍ", "X", "YES", "T", "VERDADERO")

def cerca_flexible_fitxer(nom_sollicitat):
    """Cerca un fitxer a la carpeta tolerant majúscules, minúscules, accents i formats equivalents."""
    if not os.path.isdir(CARPETA_MUSICA) or not nom_sollicitat:
        return None

    nom_net = unicodedata.normalize("NFC", str(nom_sollicitat).strip())
    nom_net_lower = nom_net.lower()
    base, ext = os.path.splitext(nom_net_lower)

    # Ordre de preferència: si es demanava un format propietari, busquem primer la versió MP3/WAV/OGG
    candidats = []
    if ext:
        if ext.lower() in [".m4a", ".aac", ".wma", ".flac"]:
            candidats.append(f"{base}.mp3")
            candidats.append(f"{base}.wav")
            candidats.append(f"{base}.ogg")
        candidats.append(nom_net_lower)
        candidats.append(base)
    else:
        for extensio in [".mp3", ".wav", ".ogg", ".m4a"]:
            candidats.append(f"{nom_net_lower}{extensio}")
        candidats.append(nom_net_lower)

    for c in candidats:
        ruta = os.path.join(CARPETA_MUSICA, c)
        if os.path.isfile(ruta):
            return ruta

    for c in candidats:
        for arrel, _, fitxers in os.walk(CARPETA_MUSICA):
            for f in fitxers:
                f_norm = unicodedata.normalize("NFC", f.strip().lower())
                if f_norm == c:
                    return os.path.join(arrel, f)
    return None

def processar_dataframe(df):
    """Neteja i normalitza les columnes del full d'horaris."""
    df.columns = [str(c).strip() for c in df.columns]
    if "Hora" in df.columns:
        df["Hora"] = df["Hora"].apply(normalitzar_hora)
    return df

def obtenir_horari():
    """Descarrega l'horari de Google Sheets o recupera la còpia cau local si no hi ha connexió."""
    if URL_CSV and "EL_VOSTRE_ID_DE_PUBLICACIO" not in URL_CSV:
        try:
            res = requests.get(URL_CSV, timeout=10)
            if res.status_code == 200:
                text_csv = res.text
                df = pd.read_csv(io.StringIO(text_csv))
                df = processar_dataframe(df)

                # Desa a memòria cau local per a emergències offline
                try:
                    with open(FITXER_CACHE, "w", encoding="utf-8") as f:
                        f.write(text_csv)
                except Exception as e_c:
                    log_event(f"Avís guardant memòria cau local: {e_c}")

                return df
            else:
                log_event(f"Error descarregant horari (HTTP {res.status_code})")
        except Exception as e_net:
            log_event(f"Internet no disponible: {e_net}. S'intentarà fer servir la memòria cau local.")

    # Recuperació d'emergència si falla Internet
    if os.path.exists(FITXER_CACHE):
        try:
            with open(FITXER_CACHE, "r", encoding="utf-8") as f:
                df = pd.read_csv(io.StringIO(f.read()))
                df = processar_dataframe(df)
                log_event("Horari recuperat correctament de la memòria cau local (Mode Offline).")
                return df
        except Exception as e_cache:
            log_event(f"Error llegint memòria cau local: {e_cache}")
    return None

def _reproduir_fil(ruta, durada, fade):
    """Execució asíncrona de la reproducció amb suport resilient de rescat ffplay."""
    try:
        durada_seg = max(1, int(float(durada)))
        fade_seg = max(0.0, float(fade))
        fade_ms = int(fade_seg * 1000)

        # Si el fitxer no és natiu o pygame falla, utilitzem ffplay
        use_ffplay = ruta.lower().endswith((".m4a", ".aac", ".wma", ".flac"))

        if not use_ffplay:
            try:
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.stop()

                pygame.mixer.music.load(ruta)
                if fade_ms > 0:
                    pygame.mixer.music.play(fade_ms=fade_ms)
                else:
                    pygame.mixer.music.play()

                log_event(f"▶️ Reproduint (pygame): {os.path.basename(ruta)} ({durada_seg}s)")
                time.sleep(durada_seg)

                if fade_ms > 0:
                    pygame.mixer.music.fadeout(fade_ms)
                    time.sleep(fade_seg)

                pygame.mixer.music.stop()
                log_event(f"⏹️ Reproducció finalitzada: {os.path.basename(ruta)}")
                return
            except Exception as e_pyg:
                log_event(f"Avís pygame ({e_pyg}), activant reproductor de rescat ffplay...")
                use_ffplay = True

        if use_ffplay:
            cmd = ["ffplay", "-nodisp", "-autoexit", "-loglevel", "warning", "-t", str(durada_seg), ruta]
            log_event(f"▶️ Reproduint (ffplay rescat): {os.path.basename(ruta)} ({durada_seg}s)")
            proc = subprocess.Popen(cmd)
            proc.wait()
            log_event(f"⏹️ Reproducció finalitzada (ffplay): {os.path.basename(ruta)}")

    except Exception as e:
        log_event(f"Error reproduint àudio: {e}")

def reproduir(nom, durada, fade):
    ruta = cerca_flexible_fitxer(nom)
    if not ruta:
        log_event(f"Fitxer no trobat: '{nom}' a {CARPETA_MUSICA}")
        return

    log_event(f"DISPARADOR ACTIVAT -> {os.path.basename(ruta)} (Durada: {durada}s, Fade: {fade}s)")
    fil = threading.Thread(target=_reproduir_fil, args=(ruta, durada, fade), daemon=True)
    fil.start()

def get_dia_columna():
    dies = ["DL", "DT", "DC", "DJ", "DV", "DS/DG", "DS/DG"]
    return dies[datetime.datetime.now().weekday()]

def main():
    log_event("=========================================")
    log_event("🔔 TIMBRE MUSICAL ESCOLAR INICIAT (v2.4)")
    log_event(f"📁 Carpeta de música: {CARPETA_MUSICA}")
    log_event("=========================================")

    # Sincronització inicial del desplegable
    cancons_conegudes = llistar_cancons_locals()
    sincronitzar_llista_cancons(cancons_conegudes)

    df = obtenir_horari()
    last_update = time.time()
    last_music_check = time.time()
    last_play = ""

    while True:
        ara_dt = datetime.datetime.now()
        ara = ara_dt.strftime("%H:%M:%S")
        avui = ara_dt.strftime("%Y-%m-%d")

        # Refresc de l'horari cada 60 segons
        if time.time() - last_update > INTERVAL_ACTUALITZACIO:
            nou_df = obtenir_horari()
            if nou_df is not None:
                df = nou_df
            last_update = time.time()

        # Detecció de fitxers nous a la carpeta cada 60 segons (amb auto-conversió transparent)
        if time.time() - last_music_check > 60:
            cancons_actuals = llistar_cancons_locals()
            if cancons_actuals != cancons_conegudes:
                log_event("Canvis detectats a la carpeta de música. Actualitzant desplegables...")
                sincronitzar_llista_cancons(cancons_actuals)
                cancons_conegudes = cancons_actuals
            last_music_check = time.time()

        # Comprovació de coincidència horària
        if df is not None and not df.empty:
            col_dia = get_dia_columna()
            try:
                if col_dia in df.columns and "Hora" in df.columns:
                    ara_minut = ara[:5]
                    match = df[
                        ((df["Hora"] == ara) | (df["Hora"].str.slice(0, 5) == ara_minut)) &
                        (df[col_dia].apply(es_dia_actiu))
                    ]
                    if not match.empty:
                        fila = match.iloc[0]
                        nom_audio = str(fila.get("AUDIO", "")).strip()
                        durada = fila.get("Durada (s)", 60)
                        fade = fila.get("Fade (s)", 3)

                        clau = f"{avui}_{ara_minut}_{nom_audio}"
                        if clau != last_play:
                            reproduir(nom_audio, durada, fade)
                            last_play = clau
            except Exception as e_filtre:
                log_event(f"Error avaluant horari: {e_filtre}")

        time.sleep(1)

if __name__ == "__main__":
    main()
