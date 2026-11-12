#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
TIMBRE MUSICAL ESCOLAR - CONTROLADOR PRINCIPAL (scheduler_plantilla.py v2.3)
=============================================================================
Autor: David Cordones (2026)
Llicència de codi: AGPL v3 (Projecte de codi lliure educatiu)
-----------------------------------------------------------------------------
Característiques principals:
- Sincronització periòdica d'horaris des de Google Sheets (publicat en CSV).
- Sincronització automàtica del desplegable de cançons cap al full de càlcul
  mitjançant Google Apps Script (Webhook segur amb Token).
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
EXTENSIONS_AUDIO = (".mp3", ".wav", ".ogg", ".m4a")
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

# Assegurar volum màxim al connector analògic Jack 3.5mm de la Raspberry Pi
try:
    subprocess.run(['amixer', '-c', '0', 'sset', 'PCM', '100%'], capture_output=True)
    subprocess.run(['amixer', '-c', '0', 'sset', 'PCM', 'unmute'], capture_output=True)
except Exception as e_vol:
    log_event(f"Avís configurant volum ALSA: {e_vol}")

try:
    pygame.mixer.init()
    log_event(f"Subsistema àudio inicialitzat: {pygame.mixer.get_init()}")
except Exception as e:
    log_event(f"Error inicialitzant àudio (pygame.mixer): {e}")

def llistar_cancons_locals():
    """Retorna la llista ordenada de tots els fitxers d'àudio vàlids de la carpeta."""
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
    """Cerca un fitxer a la carpeta tolerant majúscules, minúscules i accents NFC/NFD."""
    if not os.path.isdir(CARPETA_MUSICA):
        return None

    nom_norm = unicodedata.normalize("NFC", str(nom_sollicitat).strip().lower())

    for arrel, _, fitxers in os.walk(CARPETA_MUSICA):
        for f in fitxers:
            f_norm = unicodedata.normalize("NFC", f.strip().lower())
            if f_norm == nom_norm:
                return os.path.join(arrel, f)
            # Cerca sense extensió si no s'ha indicat
            if os.path.splitext(f_norm)[0] == nom_norm:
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
    """Execució asíncrona de la reproducció per no aturar el bucle del rellotge."""
    try:
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()

        pygame.mixer.music.load(ruta)
        fade_ms = int(max(0, float(fade)) * 1000)
        durada_seg = max(1, int(float(durada)))

        if fade_ms > 0:
            pygame.mixer.music.play(fade_ms=fade_ms)
        else:
            pygame.mixer.music.play()

        time.sleep(durada_seg)

        if fade_ms > 0:
            pygame.mixer.music.fadeout(fade_ms)
            time.sleep(float(fade))

        pygame.mixer.music.stop()
        log_event(f"⏹️ Reproducció finalitzada: {os.path.basename(ruta)}")
    except Exception as e:
        log_event(f"Error reproduint àudio: {e}")

def reproduir(nom, durada, fade):
    ruta = cerca_flexible_fitxer(nom)
    if not ruta:
        log_event(f"Fitxer no trobat: '{nom}' a {CARPETA_MUSICA}")
        return

    log_event(f"▶️ Reproduint: {os.path.basename(ruta)} (Durada: {durada}s, Fade: {fade}s)")
    fil = threading.Thread(target=_reproduir_fil, args=(ruta, durada, fade), daemon=True)
    fil.start()

def get_dia_columna():
    dies = ["DL", "DT", "DC", "DJ", "DV", "DS/DG", "DS/DG"]
    return dies[datetime.datetime.now().weekday()]

def main():
    log_event("=========================================")
    log_event("🔔 TIMBRE MUSICAL ESCOLAR INICIAT (v2.3)")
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

        # Detecció de fitxers nous a la carpeta cada 60 segons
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
                    match = df[(df["Hora"] == ara) & (df[col_dia].apply(es_dia_actiu))]
                    if not match.empty:
                        fila = match.iloc[0]
                        nom_audio = str(fila.get("AUDIO", "")).strip()
                        durada = fila.get("Durada (s)", 60)
                        fade = fila.get("Fade (s)", 3)

                        clau = f"{avui}_{ara}_{nom_audio}"
                        if clau != last_play:
                            reproduir(nom_audio, durada, fade)
                            last_play = clau
            except Exception as e_filtre:
                log_event(f"Error avaluant horari: {e_filtre}")

        time.sleep(1)

if __name__ == "__main__":
    main()
