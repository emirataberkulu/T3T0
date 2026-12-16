import tkinter as tk
from tkinter import messagebox
import random
import json
import os
import sys
import shutil
import time
import wave
import struct
import math
import tempfile
import platform
import subprocess
import ctypes
import socket
from collections import deque

if platform.system() == "Windows":
    import winsound

try:
    import pygame
    PYGAME_MEVCUT = True
except ImportError:
    PYGAME_MEVCUT = False

try:
    from PIL import Image, ImageTk, ImageSequence, ImageOps
    PIL_MEVCUT = True
except ImportError:
    PIL_MEVCUT = False

# PyInstaller (--onefile) ve normal Python çalıştırma yolları
if getattr(sys, "frozen", False):
    UYGULAMA_KLASORU = os.path.dirname(os.path.abspath(sys.executable))
    KAYNAK_KLASORU = getattr(sys, "_MEIPASS", UYGULAMA_KLASORU)
else:
    UYGULAMA_KLASORU = os.path.dirname(os.path.abspath(__file__))
    KAYNAK_KLASORU = UYGULAMA_KLASORU

KLASOR_YOLU = KAYNAK_KLASORU


def kaynak_yolu_bul(dosya_adi):
    """Önce uygulama yanındaki klasöre, yoksa gömülü kaynak klasörüne bakar."""
    for kok in (UYGULAMA_KLASORU, KAYNAK_KLASORU):
        for alt in ("", "images", "musics"):
            yol = os.path.join(kok, alt, dosya_adi) if alt else os.path.join(kok, dosya_adi)
            if os.path.exists(yol):
                return yol
    return None


# Oyun Temel Ayarları
OYUN_BASLIGI = "T3T0"
GENISLIK = 10
YUKSEKLIK = 20
TEMEL_KARE_BOYUTU = 30
TEMEL_ONIZLEME_KARE = 18
BASLANGIC_HIZI = 500
SKOR_DOSYASI = os.path.join(UYGULAMA_KLASORU, "skorlar.json")

# İlk çalıştırmada gömülü skorlar.json varsa uygulama yanına kopyala
if not os.path.exists(SKOR_DOSYASI):
    gomulu_skor = os.path.join(KAYNAK_KLASORU, "skorlar.json")
    if os.path.exists(gomulu_skor) and os.path.abspath(gomulu_skor) != os.path.abspath(SKOR_DOSYASI):
        try:
            shutil.copy2(gomulu_skor, SKOR_DOSYASI)
        except Exception:
            pass

# Spell Ayarları
MASTER_SPARK_CD_4DK = 30.0            # 4 Dakika modunda saniye
MASTER_SPARK_CD_SINIRSIZ = 40.0       # Sınırsız modda saniye
PHILOSOPHER_STONE_BLOK_4DK = 60       # 4 Dakika modunda blok sayısı
PHILOSOPHER_STONE_BLOK_SINIRSIZ = 80  # Sınırsız mod blok sayısı
PHILOSOPHER_STONE_HIZ_CARPANI = 0.8
SAKUYA_TIME_STOP_SURE = 13.0          # saniye
SAKUYA_TETRIS_HEDEF_SINIRSIZ = 16     # Sınırsız modda gereken 4'lü satır silme sayısı

# 4 Dakika Modu Dinamik Müzik Ayarları
TEHLIKE_PITCH_CARPANI = 1.06          # En üstten 5. sırada blok olunca hafif inceltme

MASTER_SPARK_SPRITE_ADAYLARI = [
    "images.png",
    "marisa.png",
    "master_spark.png",
    "spell_marisa.png",
    "images.jpg",
]

PHILOSOPHER_STONE_SPRITE_ADAYLARI = [
    "76598.gif",
    "patchouli.gif",
    "philosopher_stone.gif",
    "76598.png",
    "patchouli.png",
]

SAKUYA_WATCH_SPRITE_ADAYLARI = [
    "639265473799113106.png",
    "sakuya_watch.png",
    "sakuya_time.png",
]

SAKUYA_THROW_SPRITE_ADAYLARI = [
    "ddi1tlv-29215ce0-b11d-447f-ba81-d4bfd7682858.png",
    "sakuya_throw.png",
    "sakuya.png",
]

# Arka Plan Görseli Adayları
ARKA_PLAN_ADAYLARI = [
    "MV5BOGMyYTNmMzctYzg4Ni00YTU3LTgzMzctZmFlZTNkOGFmZTBkXkEyXkFqcGdeQXRyYW5zY29kZS13b3JrZmxvdw@@._V1_.jpg",
    "bg.jpg",
    "bg.png",
    "arkaplan.jpg",
    "arkaplan.png",
]

# Ses Dosyası Adayları
SES_ADAYLARI = {
    "clear": ["clear.wav", "clear.mp3", "driken5482-retro-coin-3-236679.wav", "driken5482-retro-coin-3-236679.mp3"],
    "startup": ["startup.mp3", "startup.wav", "nintendo-game-boy-startup.mp3", "nintendo-game-boy-startup.wav"],
    "drop": ["drop.mp3", "drop.wav", "scrabble-tetris-tile-explode-small.mp3", "scrabble-tetris-tile-explode-small.wav"],
    "tetris": ["tetris.mp3", "tetris.wav", "nes-tetris-sound-effect-tetris-clear.mp3", "nes-tetris-sound-effect-tetris-clear.wav"],
    "master_spark": [
        "master_spark.mp3", "master_spark.wav", "master_spark.ogg",
        "masterspark.mp3", "masterspark.wav",
        "AWP Sound Effect.mp3", "awp.mp3", "awp.wav",
        "marisa.mp3", "marisa.wav",
        "laser.mp3", "laser.wav", "laser.ogg",
        "lazer.mp3", "lazer.wav", "lazer.ogg",
        "beam.mp3", "beam.wav", "beam.ogg",
        "explosion.mp3", "explosion.wav", "explosion.ogg",
        "patlama.mp3", "patlama.wav", "patlama.ogg",
        "blast.mp3", "blast.wav",
        "z_spell.mp3", "z_spell.wav",
        "z.mp3", "z.wav",
    ],
    "philosopher_stone": [
        "spell_card.mp3", "spell_card.wav", "spell_card.ogg",
        "spellcard.mp3", "spellcard.wav",
        "philosopher_stone.mp3", "philosopher_stone.wav",
        "patchouli.mp3", "patchouli.wav",
        "x_spell.mp3", "x_spell.wav",
        "x.mp3", "x.wav",
    ],
    "sakuya_stop": [
        "custom_time_stop.mp3", "custom_time_stop.wav", "custom_time_stop.ogg",
        "custom time stop.mp3", "custom time stop.wav", "custom time stop.ogg",
        "time_stop.mp3", "time_stop.wav", "time_stop.ogg",
        "time stop.mp3", "time stop.wav",
        "timestop.mp3", "timestop.wav",
        "sakuya_stop.mp3", "sakuya_stop.wav",
        "sakuya_time.mp3", "sakuya_time.wav",
        "za_warudo.mp3", "za_warudo.wav",
        "c_spell.mp3", "c_spell.wav",
        "c.mp3", "c.wav",
    ],
    "sakuya_knife": [
        "thro_knife.mp3", "thro_knife.wav", "thro_knife.ogg",
        "thro knife.mp3", "thro knife.wav", "thro knife.ogg",
        "throw_knife.mp3", "throw_knife.wav", "throw_knife.ogg",
        "throw knife.mp3", "throw knife.wav", "throw knife.ogg",
        "knife.mp3", "knife.wav", "knife.ogg",
        "knives.mp3", "knives.wav",
        "bicak.mp3", "bicak.wav", "bicak.ogg",
        "bıçak.mp3", "bıçak.wav", "bıçak.ogg",
        "sakuya_knife.mp3", "sakuya_knife.wav",
        "slash.mp3", "slash.wav",
    ],
    "menu_music": [
        "Main Menu - Mario Kart Wii (Soundtrack).mp3",
        "menu.mp3", "menu.wav", "menu.ogg",
        "main_menu.mp3", "main_menu.wav",
        "ana_menu.mp3", "ana_menu.wav",
        "bgm.mp3", "bgm.wav",
    ],
    "4dk_music": [
        "Coconut Mall - Mario Kart Wii (Soundtrack).mp3",
        "4dk.mp3", "4dk.wav", "4dk.ogg",
        "4_dakika.mp3", "4_dakika.wav", "4_dakika.ogg",
        "ultra.mp3", "ultra.wav", "ultra.ogg",
        "coconut_mall.mp3", "coconut_mall.wav",
        "mario_kart_wii.mp3", "mario_kart_wii.wav",
        "oyun.mp3", "oyun.wav",
        "game.mp3", "game.wav",
    ],
    "normal_music": [
        "40_satir.mp3", "40_satir.wav", "40_satir.ogg",
        "40satir.mp3", "40satir.wav", "40satir.ogg",
        "sprint.mp3", "sprint.wav", "sprint.ogg",
        "sinirsiz.mp3", "sinirsiz.wav", "sinirsiz.ogg",
        "sınırsız.mp3", "sınırsız.wav", "sınırsız.ogg",
        "marathon.mp3", "marathon.wav", "marathon.ogg",
        "endless.mp3", "endless.wav", "endless.ogg",
        "klasik.mp3", "klasik.wav", "klasik.ogg",
        "classic.mp3", "classic.wav", "classic.ogg",
        "normal.mp3", "normal.wav", "normal.ogg",
        "midsummer.mp3", "midsummer.wav", "midsummer.ogg",
        "long_midsummer_nights.mp3", "long_midsummer_nights.wav",
        "Long Midsummer Nights.mp3", "Long Midsummer Nights.wav",
        "Midsummer.mp3", "Midsummer.wav",
    ],
    "gameover_music": [
        "Game Over - Kirby Star Allies Music.mp3",
        "sonuc.mp3", "sonuc.wav", "sonuc.ogg",
        "sonuç.mp3", "sonuç.wav", "sonuç.ogg",
        "bitis.mp3", "bitis.wav", "bitis.ogg",
        "bitiş.mp3", "bitiş.wav", "bitiş.ogg",
        "gameover.mp3", "gameover.wav", "gameover.ogg",
        "game_over.mp3", "game_over.wav", "game_over.ogg",
        "skor.mp3", "skor.wav", "skor.ogg",
        "score.mp3", "score.wav", "score.ogg",
        "results.mp3", "results.wav", "results.ogg",
        "result.mp3", "result.wav", "result.ogg",
        "finish.mp3", "finish.wav", "finish.ogg",
    ],
}

# Standart 7 Tetris Bloğu
TEMEL_SEKILLER = {
    'I': ([[1, 1, 1, 1]], '#00F0F0'),
    'O': ([[1, 1], [1, 1]], '#F0F000'),
    'T': ([[0, 1, 0], [1, 1, 1]], '#A000F0'),
    'S': ([[0, 1, 1], [1, 1, 0]], '#00F000'),
    'Z': ([[1, 1, 0], [0, 1, 1]], '#F00000'),
    'J': ([[1, 0, 0], [1, 1, 1]], '#0000F0'),
    'L': ([[0, 0, 1], [1, 1, 1]], '#F0A000'),
}

# Tüm Şekiller (Philosopher's Stone ile gelen 1x1 nokta bloğu dahil)
SEKILLER = {
    **TEMEL_SEKILLER,
    '.': ([[1]], '#FF66CC'),
}


class SesYoneticisi:
    """Windows ve Linux üzerinde ses efektlerini ve kesintisiz hız/ton değişimli müzikleri yönetir."""

    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        self.onbellek = {}
        self.sfx_pygame_cache = {}
        self.ses_sayaci = 0
        self.bulunan_dosyalar = {}
        self.ornek_hizi_cache = {}
        self.sure_cache = {}
        self.muzik_varyant_cache = {}
        self.manuel_sarki_degisti = False

        # Müzik durumu
        self.muzik_seviyesi = 100  # %0 - %100 (%10 adım)
        self.muzik_caliyor = False
        self.aktif_muzik_yolu = None
        self.istenen_muzik_yolu = None
        self.muzik_hizi = 1.0
        self.muzik_pitch = 1.0
        self.muzik_pozisyon_sn = 0.0
        self.muzik_son_guncelleme = 0.0
        self.aktif_backend = None

        self.muzik_process = None
        self.muzik_ipc_socket = None
        self.pygame_hazir = False

        if PYGAME_MEVCUT:
            try:
                pygame.mixer.init()
                self.pygame_hazir = True
            except Exception:
                self.pygame_hazir = False

        self.dosyalari_tara()

    def dosyalari_tara(self):
        # Klasördeki tüm ses dosyalarını topla
        tum_sesler = []
        gorulen_yollar = set()
        for kok in (UYGULAMA_KLASORU, KAYNAK_KLASORU):
            for alt in ("", "musics"):
                taranacak = os.path.join(kok, alt) if alt else kok
                try:
                    for dosya in sorted(os.listdir(taranacak)):
                        if dosya.lower().endswith((".mp3", ".wav", ".ogg", ".flac", ".m4a")):
                            tam_yol = os.path.abspath(os.path.join(taranacak, dosya))
                            if tam_yol not in gorulen_yollar:
                                gorulen_yollar.add(tam_yol)
                                tum_sesler.append(tam_yol)
                except Exception:
                    pass

        sfx_turleri = (
            "clear", "startup", "drop", "tetris",
            "master_spark", "philosopher_stone",
            "sakuya_stop", "sakuya_knife",
        )
        for tur in sfx_turleri:
            bulunan = None
            for dosya_adi in SES_ADAYLARI[tur]:
                tam_yol = kaynak_yolu_bul(dosya_adi)
                if tam_yol:
                    bulunan = tam_yol
                    break
            self.bulunan_dosyalar[tur] = bulunan

        def _atanmis_sfx_yollari():
            return {
                os.path.abspath(y)
                for k, y in self.bulunan_dosyalar.items()
                if k in sfx_turleri and y
            }

        # Anahtar kelimeyle spell seslerini eşleştir
        if not self.bulunan_dosyalar.get("master_spark"):
            atanmis = _atanmis_sfx_yollari()
            for s in tum_sesler:
                if os.path.abspath(s) in atanmis:
                    continue
                ad_kucuk = os.path.basename(s).lower()
                if any(k in ad_kucuk for k in ("master", "spark", "marisa", "awp", "laser", "lazer", "beam", "explosion", "patlama", "blast", "boom")):
                    self.bulunan_dosyalar["master_spark"] = s
                    break

        if not self.bulunan_dosyalar.get("philosopher_stone"):
            atanmis = _atanmis_sfx_yollari()
            for s in tum_sesler:
                if os.path.abspath(s) in atanmis:
                    continue
                ad_kucuk = os.path.basename(s).lower()
                if any(k in ad_kucuk for k in ("spell", "card", "philosopher", "patchouli")):
                    self.bulunan_dosyalar["philosopher_stone"] = s
                    break

        if not self.bulunan_dosyalar.get("sakuya_stop"):
            atanmis = _atanmis_sfx_yollari()
            for s in tum_sesler:
                if os.path.abspath(s) in atanmis:
                    continue
                ad_kucuk = os.path.basename(s).lower()
                if any(k in ad_kucuk for k in ("time stop", "time_stop", "timestop", "sakuya", "warudo", "clock", "saat", "stop")):
                    self.bulunan_dosyalar["sakuya_stop"] = s
                    break

        if not self.bulunan_dosyalar.get("sakuya_knife"):
            atanmis = _atanmis_sfx_yollari()
            for s in tum_sesler:
                if os.path.abspath(s) in atanmis:
                    continue
                ad_kucuk = os.path.basename(s).lower()
                if any(k in ad_kucuk for k in ("knife", "knives", "thro", "throw", "bicak", "bıçak", "blade", "slash")):
                    self.bulunan_dosyalar["sakuya_knife"] = s
                    break

        # Bilinen ses efektleri dışındaki dosyaları ayır
        bilinen_sfx_yollari = _atanmis_sfx_yollari()
        diger_sesler = [s for s in tum_sesler if os.path.abspath(s) not in bilinen_sfx_yollari]

        if not (
            self.manuel_sarki_degisti
            and self.bulunan_dosyalar.get("menu_music")
            and os.path.exists(self.bulunan_dosyalar["menu_music"])
            and self.bulunan_dosyalar.get("4dk_music")
            and os.path.exists(self.bulunan_dosyalar["4dk_music"])
        ):
            # 1. Ana Menü Müziği
            bulunan_menu = None
            for dosya_adi in SES_ADAYLARI["menu_music"]:
                tam_yol = kaynak_yolu_bul(dosya_adi)
                if tam_yol and os.path.abspath(tam_yol) not in bilinen_sfx_yollari:
                    bulunan_menu = tam_yol
                    break

            if not bulunan_menu:
                for m in diger_sesler:
                    ad_kucuk = os.path.basename(m).lower()
                    if any(k in ad_kucuk for k in ("main menu", "main_menu", "menu", "menü", "bgm")):
                        bulunan_menu = m
                        break

            # 2. 4 Dakika Modu Müziği
            bulunan_4dk = None
            for dosya_adi in SES_ADAYLARI["4dk_music"]:
                tam_yol = kaynak_yolu_bul(dosya_adi)
                if tam_yol and os.path.abspath(tam_yol) not in bilinen_sfx_yollari:
                    bulunan_4dk = tam_yol
                    break

            if not bulunan_4dk:
                for m in diger_sesler:
                    ad_kucuk = os.path.basename(m).lower()
                    if any(k in ad_kucuk for k in ("coconut", "4dk", "4_dakika", "ultra")):
                        if not bulunan_menu or os.path.abspath(m) != os.path.abspath(bulunan_menu):
                            bulunan_4dk = m
                            break

            self.bulunan_dosyalar["menu_music"] = bulunan_menu
            self.bulunan_dosyalar["4dk_music"] = bulunan_4dk

        # 3. Oyun Sonu / Skor Tablosu Müziği
        ayrilmis_muzikler = bilinen_sfx_yollari | {
            os.path.abspath(y)
            for y in (self.bulunan_dosyalar.get("menu_music"), self.bulunan_dosyalar.get("4dk_music"))
            if y
        }

        bulunan_gameover = None
        for dosya_adi in SES_ADAYLARI["gameover_music"]:
            tam_yol = kaynak_yolu_bul(dosya_adi)
            if tam_yol and os.path.abspath(tam_yol) not in ayrilmis_muzikler:
                bulunan_gameover = tam_yol
                break

        if not bulunan_gameover:
            for m in diger_sesler:
                if os.path.abspath(m) in ayrilmis_muzikler:
                    continue
                ad_kucuk = os.path.basename(m).lower()
                if any(k in ad_kucuk for k in ("kirby", "sonuc", "sonuç", "bitis", "bitiş", "gameover", "game_over", "game over", "result", "finish", "skor", "score", "credits")):
                    bulunan_gameover = m
                    break

        self.bulunan_dosyalar["gameover_music"] = bulunan_gameover

        # 4. 40 Satır & Sınırsız Mod Müziği
        ayrilmis_tum_muzikler = ayrilmis_muzikler | (
            {os.path.abspath(bulunan_gameover)} if bulunan_gameover else set()
        )

        bulunan_normal = None
        for dosya_adi in SES_ADAYLARI["normal_music"]:
            tam_yol = kaynak_yolu_bul(dosya_adi)
            if tam_yol and os.path.abspath(tam_yol) not in ayrilmis_tum_muzikler:
                bulunan_normal = tam_yol
                break

        if not bulunan_normal:
            for m in diger_sesler:
                if os.path.abspath(m) in ayrilmis_tum_muzikler:
                    continue
                ad_kucuk = os.path.basename(m).lower()
                if any(k in ad_kucuk for k in ("40", "sprint", "sinirsiz", "sınırsız", "marathon", "endless", "klasik", "classic", "normal", "midsummer", "summer")):
                    bulunan_normal = m
                    break

        if not bulunan_normal:
            for m in diger_sesler:
                if os.path.abspath(m) not in ayrilmis_tum_muzikler:
                    bulunan_normal = m
                    break

        self.bulunan_dosyalar["normal_music"] = bulunan_normal

        # 5. Master Spark (Z) sesi özel adla konmadıysa boşta kalan ses dosyasını ata
        if not self.bulunan_dosyalar.get("master_spark"):
            tum_atananlar = {
                os.path.abspath(y)
                for y in self.bulunan_dosyalar.values()
                if y
            }
            for s in tum_sesler:
                if os.path.abspath(s) not in tum_atananlar:
                    self.bulunan_dosyalar["master_spark"] = s
                    break

    def sarkilari_yer_degistir(self):
        menu_yol = self.bulunan_dosyalar.get("menu_music")
        dort_dk_yol = self.bulunan_dosyalar.get("4dk_music")
        self.bulunan_dosyalar["menu_music"] = dort_dk_yol
        self.bulunan_dosyalar["4dk_music"] = menu_yol
        self.manuel_sarki_degisti = True

    def _ses_bilgisi_al(self, yol):
        """Dosyanın örnekleme hızını (Hz) ve toplam süresini (sn) döndürür."""
        if yol in self.ornek_hizi_cache and yol in self.sure_cache:
            return self.ornek_hizi_cache[yol], self.sure_cache[yol]

        sr = 44100
        sure = 120.0
        try:
            if yol.lower().endswith(".wav"):
                with wave.open(yol, "rb") as wf:
                    sr = wf.getframerate()
                    sure = max(1.0, wf.getnframes() / float(sr))
            elif subprocess.call(["which", "ffprobe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                out = subprocess.check_output(
                    [
                        "ffprobe", "-v", "error",
                        "-show_entries", "stream=sample_rate:format=duration",
                        "-of", "default=noprint_wrappers=1:nokey=1",
                        yol,
                    ],
                    stderr=subprocess.DEVNULL,
                ).decode("utf-8", errors="ignore").splitlines()
                for line in out:
                    line = line.strip()
                    if not line:
                        continue
                    val = float(line)
                    if val > 2000:
                        sr = int(val)
                    elif val > 0:
                        sure = val
        except Exception:
            pass

        self.ornek_hizi_cache[yol] = sr
        self.sure_cache[yol] = sure
        return sr, sure

    def _pozisyonu_guncelle(self):
        if self.muzik_caliyor and self.muzik_son_guncelleme > 0:
            simdi = time.time()
            gecen = max(0.0, simdi - self.muzik_son_guncelleme)
            self.muzik_pozisyon_sn += gecen * self.muzik_hizi
            self.muzik_son_guncelleme = simdi
            if self.aktif_muzik_yolu:
                _, sure = self._ses_bilgisi_al(self.aktif_muzik_yolu)
                if sure > 0:
                    self.muzik_pozisyon_sn %= sure

    def _varyant_wav_hazirla(self, yol, hiz, pitch):
        """Fallback oynatıcılar için hız/ton işlenmiş önbellek WAV dosyası üretir."""
        if abs(hiz - 1.0) < 0.01 and abs(pitch - 1.0) < 0.01:
            return yol

        anahtar = (yol, round(hiz, 2), round(pitch, 2))
        if anahtar in self.muzik_varyant_cache and os.path.exists(self.muzik_varyant_cache[anahtar]):
            return self.muzik_varyant_cache[anahtar]

        sr, _ = self._ses_bilgisi_al(yol)
        guvenli_ad = "".join(c if c.isalnum() else "_" for c in os.path.basename(yol))
        hedef = os.path.join(
            self.temp_dir,
            f"t3t0_bgm_{guvenli_ad}_s{int(round(hiz * 100))}_p{int(round(pitch * 100))}.wav",
        )

        if os.path.exists(hedef):
            self.muzik_varyant_cache[anahtar] = hedef
            return hedef

        try:
            if subprocess.call(["which", "ffmpeg"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                net_tempo = max(0.5, min(2.0, hiz / pitch))
                filtreler = []
                if abs(pitch - 1.0) >= 0.01:
                    filtreler.append(f"asetrate={int(round(sr * pitch))},aresample={sr}")
                if abs(net_tempo - 1.0) >= 0.01:
                    filtreler.append(f"atempo={net_tempo:.4f}")
                af_str = ",".join(filtreler)
                subprocess.run(
                    ["ffmpeg", "-y", "-i", yol, "-af", af_str, hedef],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if os.path.exists(hedef):
                    self.muzik_varyant_cache[anahtar] = hedef
                    return hedef
            elif yol.lower().endswith(".wav"):
                with wave.open(yol, "rb") as wf:
                    params = wf.getparams()
                    frames = wf.readframes(params.nframes)
                yeni_rate = int(round(params.framerate * max(hiz, pitch)))
                with wave.open(hedef, "wb") as out_wf:
                    out_wf.setnchannels(params.nchannels)
                    out_wf.setsampwidth(params.sampwidth)
                    out_wf.setframerate(yeni_rate)
                    out_wf.writeframes(frames)
                self.muzik_varyant_cache[anahtar] = hedef
                return hedef
        except Exception:
            pass

        return yol

    def _mpv_ipc_gonder(self, komut_obj):
        if not self.muzik_ipc_socket or not os.path.exists(self.muzik_ipc_socket):
            return False
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.settimeout(0.2)
            s.connect(self.muzik_ipc_socket)
            veri = (json.dumps(komut_obj) + "\n").encode("utf-8")
            s.sendall(veri)
            s.close()
            return True
        except Exception:
            return False

    def _mpv_efekt_uygula(self, yol, hiz, pitch):
        sr, _ = self._ses_bilgisi_al(yol)
        if abs(pitch - 1.0) >= 0.01:
            af_deger = f"asetrate={int(round(sr * pitch))},aresample={sr}"
            efektif_hiz = hiz / pitch
        else:
            af_deger = ""
            efektif_hiz = hiz

        ok1 = self._mpv_ipc_gonder({"command": ["set_property", "af", af_deger]})
        ok2 = self._mpv_ipc_gonder({"command": ["set_property", "speed", efektif_hiz]})
        return ok1 and ok2

    # ==========================================
    # MÜZİK KONTROLÜ (%0 KAPALI - %100 MAX, KESİNTİSİZ)
    # ==========================================
    def muzik_baslat(self, yol=None, sifirla=True):
        if yol is None:
            yol = self.bulunan_dosyalar.get("menu_music")
        self.istenen_muzik_yolu = yol

        if not yol or not os.path.exists(yol):
            return

        if sifirla:
            self.muzik_hizi = 1.0
            self.muzik_pitch = 1.0
            self.muzik_pozisyon_sn = 0.0

        if self.muzik_seviyesi <= 0:
            self.muzik_durdur(istegi_koru=True)
            return

        if self.muzik_caliyor and self.aktif_muzik_yolu == yol and not sifirla:
            self._muzik_sesini_uygula()
            return

        self.muzik_durdur(istegi_koru=True)
        self.aktif_muzik_yolu = yol
        self.muzik_son_guncelleme = time.time()
        sistem = platform.system()
        sr, sure = self._ses_bilgisi_al(yol)
        baslangic_sn = self.muzik_pozisyon_sn % sure if sure > 0 else 0.0

        try:
            # 1) Linux/CachyOS için mpv IPC: Sıfır kesintiyle canlı hız ve ton değişimi
            if sistem != "Windows" and subprocess.call(["which", "mpv"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                ipc_yol = os.path.join(self.temp_dir, f"t3t0_bgm_{os.getpid()}.sock")
                if os.path.exists(ipc_yol):
                    try:
                        os.remove(ipc_yol)
                    except Exception:
                        pass
                self.muzik_ipc_socket = ipc_yol

                if abs(self.muzik_pitch - 1.0) >= 0.01:
                    af_arg = f"--af=asetrate={int(round(sr * self.muzik_pitch))},aresample={sr}"
                    efektif_hiz = self.muzik_hizi / self.muzik_pitch
                else:
                    af_arg = "--af="
                    efektif_hiz = self.muzik_hizi

                komut = [
                    "mpv", "--no-video", "--really-quiet", "--loop=inf",
                    f"--volume={self.muzik_seviyesi}",
                    f"--speed={efektif_hiz:.4f}",
                    af_arg,
                    f"--input-ipc-server={ipc_yol}",
                ]
                if baslangic_sn > 0.05:
                    komut.append(f"--start={baslangic_sn:.2f}")
                komut.append(yol)

                self.muzik_process = subprocess.Popen(
                    komut,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.muzik_caliyor = True
                self.aktif_backend = "mpv"
                return

            # 2) Fallback varyant dosyası (hız / ton uygulanmış)
            calinacak_yol = self._varyant_wav_hazirla(yol, self.muzik_hizi, self.muzik_pitch)
            olcekli_baslangic = baslangic_sn / max(0.5, self.muzik_hizi)

            if self.pygame_hazir:
                pygame.mixer.music.load(calinacak_yol)
                pygame.mixer.music.set_volume(self.muzik_seviyesi / 100.0)
                try:
                    pygame.mixer.music.play(-1, start=olcekli_baslangic)
                except Exception:
                    pygame.mixer.music.play(-1)
                self.muzik_caliyor = True
                self.aktif_backend = "pygame"
                return

            if sistem == "Windows":
                mci = ctypes.windll.winmm.mciSendStringW
                mci("close t3t0_bgm", None, 0, 0)
                mci(f'open "{calinacak_yol}" type mpegvideo alias t3t0_bgm', None, 0, 0)
                mci("set t3t0_bgm time format milliseconds", None, 0, 0)
                mci(f"setaudio t3t0_bgm volume to {int(self.muzik_seviyesi * 10)}", None, 0, 0)
                baslangic_ms = int(olcekli_baslangic * 1000)
                if baslangic_ms > 50:
                    mci(f"play t3t0_bgm from {baslangic_ms} repeat", None, 0, 0)
                else:
                    mci("play t3t0_bgm repeat", None, 0, 0)
                self.muzik_caliyor = True
                self.aktif_backend = "winmm"
                return

            if subprocess.call(["which", "ffplay"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                komut = [
                    "ffplay", "-nodisp", "-loglevel", "quiet",
                    "-loop", "0",
                    "-volume", str(self.muzik_seviyesi),
                ]
                if olcekli_baslangic > 0.05:
                    komut.extend(["-ss", f"{olcekli_baslangic:.2f}"])
                komut.append(calinacak_yol)
                self.muzik_process = subprocess.Popen(
                    komut,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.muzik_caliyor = True
                self.aktif_backend = "ffplay"
        except Exception:
            self.muzik_caliyor = False

    def muzik_efekt_ayarla(self, hedef_hiz, hedef_pitch):
        """Şarkıyı durdurmadan, kaldığı yerden hız ve ton (pitch) günceller."""
        hiz_degisti = abs(hedef_hiz - self.muzik_hizi) > 0.01
        pitch_degisti = abs(hedef_pitch - self.muzik_pitch) > 0.01

        if not hiz_degisti and not pitch_degisti:
            return

        self._pozisyonu_guncelle()
        self.muzik_hizi = hedef_hiz
        self.muzik_pitch = hedef_pitch

        if not self.muzik_caliyor or not self.aktif_muzik_yolu:
            return

        if self.aktif_backend == "mpv":
            if self._mpv_efekt_uygula(self.aktif_muzik_yolu, hedef_hiz, hedef_pitch):
                return

        yol = self.aktif_muzik_yolu
        self.muzik_baslat(yol, sifirla=False)

    def _muzik_sesini_uygula(self):
        if not self.muzik_caliyor:
            return

        try:
            if self.aktif_backend == "mpv":
                if self._mpv_ipc_gonder({"command": ["set_property", "volume", self.muzik_seviyesi]}):
                    return

            if self.pygame_hazir and self.aktif_backend == "pygame":
                pygame.mixer.music.set_volume(self.muzik_seviyesi / 100.0)
                return

            if platform.system() == "Windows" and self.aktif_backend == "winmm":
                mci = ctypes.windll.winmm.mciSendStringW
                mci(f"setaudio t3t0_bgm volume to {int(self.muzik_seviyesi * 10)}", None, 0, 0)
                return

            if self.aktif_muzik_yolu:
                self._pozisyonu_guncelle()
                self.muzik_baslat(self.aktif_muzik_yolu, sifirla=False)
        except Exception:
            pass

    def muzik_seviye_ayarla(self, yeni_seviye):
        yeni_seviye = max(0, min(100, int(round(yeni_seviye / 10.0)) * 10))
        self.muzik_seviyesi = yeni_seviye

        if yeni_seviye <= 0:
            self._pozisyonu_guncelle()
            self.muzik_durdur(istegi_koru=True)
        else:
            if self.muzik_caliyor:
                self._muzik_sesini_uygula()
            elif self.istenen_muzik_yolu:
                self.muzik_baslat(self.istenen_muzik_yolu, sifirla=False)

    def muzik_durdur(self, istegi_koru=False):
        if not istegi_koru:
            self.istenen_muzik_yolu = None
        self.muzik_caliyor = False
        self.aktif_muzik_yolu = None
        self.aktif_backend = None

        try:
            if self.pygame_hazir:
                pygame.mixer.music.stop()
        except Exception:
            pass

        if platform.system() == "Windows":
            try:
                mci = ctypes.windll.winmm.mciSendStringW
                mci("stop t3t0_bgm", None, 0, 0)
                mci("close t3t0_bgm", None, 0, 0)
            except Exception:
                pass

        if self.muzik_process is not None:
            try:
                self.muzik_process.terminate()
                self.muzik_process.wait(timeout=0.3)
            except Exception:
                try:
                    self.muzik_process.kill()
                except Exception:
                    pass
            self.muzik_process = None

        if self.muzik_ipc_socket and os.path.exists(self.muzik_ipc_socket):
            try:
                os.remove(self.muzik_ipc_socket)
            except Exception:
                pass
            self.muzik_ipc_socket = None

    # ==========================================
    # SES EFEKTLERİ (SFX)
    # ==========================================
    def _varsayilan_wav_olustur(self, hedef_yol):
        sample_rate = 44100
        sure = 0.18
        n_samples = int(sample_rate * sure)
        with wave.open(hedef_yol, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            for i in range(n_samples):
                t = i / sample_rate
                frekans = 520 + (t * 900)
                zarf = max(0.0, 1.0 - (t / sure))
                deger = int(32767 * 0.4 * zarf * math.sin(2 * math.pi * frekans * t))
                wav_file.writeframes(struct.pack('<h', deger))

    def _tonlanmis_wav_hazirla(self, kaynak_wav, seviye):
        if seviye in self.onbellek and os.path.exists(self.onbellek[seviye]):
            return self.onbellek[seviye]

        if seviye == 0:
            self.onbellek[0] = kaynak_wav
            return kaynak_wav

        hedef = os.path.join(self.temp_dir, f"t3t0_combo_pitch_{seviye}.wav")
        try:
            with wave.open(kaynak_wav, 'rb') as wf:
                params = wf.getparams()
                frames = wf.readframes(params.nframes)

            carpan = 1.08 ** seviye
            yeni_framerate = int(params.framerate * carpan)

            with wave.open(hedef, 'wb') as out_wf:
                out_wf.setnchannels(params.nchannels)
                out_wf.setsampwidth(params.sampwidth)
                out_wf.setframerate(yeni_framerate)
                out_wf.writeframes(frames)

            self.onbellek[seviye] = hedef
            return hedef
        except Exception:
            return kaynak_wav

    def genel_ses_oynat(self, tam_yol, benzersiz_alias=True, hiz_carpani=1.0):
        if not tam_yol or not os.path.exists(tam_yol):
            return

        sistem = platform.system()
        try:
            if sistem == "Windows":
                self.ses_sayaci += 1
                alias = f"t3t0_sfx_{self.ses_sayaci % 16}" if benzersiz_alias else "t3t0_single"
                mci = ctypes.windll.winmm.mciSendStringW
                mci(f"close {alias}", None, 0, 0)
                rc_open = mci(f'open "{tam_yol}" type mpegvideo alias {alias}', None, 0, 0)
                if rc_open == 0:
                    if abs(hiz_carpani - 1.0) > 0.01:
                        mci_hiz = int(1000 * hiz_carpani)
                        mci(f"set {alias} speed {mci_hiz}", None, 0, 0)
                    rc_play = mci(f"play {alias}", None, 0, 0)
                    if rc_play == 0:
                        return
                    mci(f"close {alias}", None, 0, 0)

                if self.pygame_hazir and abs(hiz_carpani - 1.0) <= 0.01:
                    ses_obj = self.sfx_pygame_cache.get(tam_yol)
                    if ses_obj is None:
                        ses_obj = pygame.mixer.Sound(tam_yol)
                        self.sfx_pygame_cache[tam_yol] = ses_obj
                    ses_obj.play()
            else:
                if abs(hiz_carpani - 1.0) > 0.01 and subprocess.call(["which", "ffplay"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                    yeni_rate = int(44100 * hiz_carpani)
                    subprocess.Popen(
                        ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", "-af", f"asetrate={yeni_rate},aresample=44100", tam_yol],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                    )
                    return

                komutlar = [
                    ("mpv", ["mpv", "--no-video", "--really-quiet", tam_yol]),
                    ("mpg123", ["mpg123", "-q", tam_yol]),
                    ("ffplay", ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", tam_yol]),
                    ("cvlc", ["cvlc", "--play-and-exit", "--quiet", tam_yol]),
                    ("pw-play", ["pw-play", tam_yol]),
                    ("paplay", ["paplay", tam_yol]),
                    ("aplay", ["aplay", "-q", tam_yol]),
                ]
                for arac, args in komutlar:
                    if subprocess.call(["which", arac], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        break
        except Exception:
            pass

    def oynat(self, combo_sayaci):
        inceltme_seviyesi = min(max(0, combo_sayaci - 1), 6)
        carpan = 1.08 ** inceltme_seviyesi

        kaynak = self.bulunan_dosyalar.get("clear")

        if kaynak and os.path.exists(kaynak):
            if kaynak.lower().endswith(".wav"):
                tonlu_wav = self._tonlanmis_wav_hazirla(kaynak, inceltme_seviyesi)
                if platform.system() == "Windows":
                    try:
                        winsound.PlaySound(tonlu_wav, winsound.SND_FILENAME | winsound.SND_ASYNC)
                        return
                    except Exception:
                        pass
                self.genel_ses_oynat(tonlu_wav, benzersiz_alias=True, hiz_carpani=1.0)
            else:
                self.genel_ses_oynat(kaynak, benzersiz_alias=True, hiz_carpani=carpan)
        else:
            yedek = os.path.join(self.temp_dir, "t3t0_fallback_clear.wav")
            if not os.path.exists(yedek):
                self._varsayilan_wav_olustur(yedek)
            tonlu_wav = self._tonlanmis_wav_hazirla(yedek, inceltme_seviyesi)
            if platform.system() == "Windows":
                winsound.PlaySound(tonlu_wav, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                self.genel_ses_oynat(tonlu_wav, benzersiz_alias=True, hiz_carpani=1.0)

    def acilis_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("startup"), benzersiz_alias=False)

    def dusme_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("drop"), benzersiz_alias=True)

    def tetris_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("tetris"), benzersiz_alias=True)

    def master_spark_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("master_spark"), benzersiz_alias=True)

    def philosopher_stone_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("philosopher_stone"), benzersiz_alias=True)

    def sakuya_stop_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("sakuya_stop"), benzersiz_alias=True)

    def sakuya_knife_oynat(self):
        self.genel_ses_oynat(self.bulunan_dosyalar.get("sakuya_knife"), benzersiz_alias=True)


class TetrisApp:
    def __init__(self, root):
        self.root = root
        self.root.title(OYUN_BASLIGI)
        self.root.resizable(False, False)
        self.root.configure(bg='#1e1e1e')

        self.ses_acik = tk.BooleanVar(value=True)
        self.tam_ekran = tk.BooleanVar(value=False)
        self.ses_yoneticisi = SesYoneticisi()

        self.root.protocol("WM_DELETE_WINDOW", self.uygulamayi_kapat)

        # Tam ekranda etrafı kaplayan arka plan canvas'ı
        self.bg_canvas = tk.Canvas(self.root, bg='#1e1e1e', highlightthickness=0, bd=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_canvas.bind("<Configure>", self._arka_plan_yeniden_ciz)
        self.bg_photo = None
        self.bg_cache_key = None

        # Spell sprite önbellekleri
        self.tekil_sprite_cache = {}
        self.ms_aktif_photo = None
        self.ps_frames_cache = {}
        self.ps_aktif_photo = None
        self.sakuya_watch_photo = None
        self.sakuya_throw_photo = None

        # Ortalanmış oyun/menü çerçevesi (Tam ekranda bozulmadan 1.5x ölçeklenir)
        self.container = tk.Frame(self.root, bg='#1e1e1e', padx=20, pady=20)
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        self.dongu_id = None
        self.zamanlayici_id = None
        self.combo_temizle_id = None
        self.sarsinti_id = None
        self.kirilma_anim_id = None
        self.kirilma_parcalari = []
        self.kirilma_catlaklari = []
        self.kirilma_kaynak_hucreler = []
        self.aktif_oyun_ekrani = False
        self.pause_overlay = None
        self.pause_ayarlari_acik = False
        self.mevcut_ekran = "ana_menu"
        self.oyun_modu = "sinirsiz"
        self.za_warudo_tema_aktif = False

        # F11 ile tam ekran aç/kapat
        self.root.bind("<F11>", lambda e: self.tam_ekran_degistir(not self.tam_ekran.get()))

        self.ana_menuyu_goster()

        if self.ses_acik.get():
            self.root.after(200, self.ses_yoneticisi.acilis_oynat)

    def uygulamayi_kapat(self):
        self.ses_yoneticisi.muzik_durdur()
        self.root.destroy()

    # ==========================================
    # ZA WARUDO NEGATİF / INVERTED RENK YARDIMCILARI
    # ==========================================
    def _renk_tersle(self, renk):
        """#RRGGBB rengini negatif/inverted (#FFFFFF - RGB) karşılığına çevirir."""
        if not isinstance(renk, str) or not renk.startswith("#"):
            return renk
        hex_str = renk[1:]
        if len(hex_str) == 3:
            hex_str = "".join(c * 2 for c in hex_str)
        if len(hex_str) != 6:
            return renk
        try:
            r = 255 - int(hex_str[0:2], 16)
            g = 255 - int(hex_str[2:4], 16)
            b = 255 - int(hex_str[4:6], 16)
            return f"#{r:02x}{g:02x}{b:02x}"
        except ValueError:
            return renk

    def _za_warudo_negatif_aktif_mi(self):
        adim = getattr(self, "sakuya_zaman_intro_adimi", 0)
        # 1-10 arası tam negatif + 11. adımda anlık kırılma + 12. adımda son negatif flaş
        return adim in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)

    def _za_warudo_tema_guncelle(self, negatif):
        if self.za_warudo_tema_aktif == negatif:
            return
        self.za_warudo_tema_aktif = negatif

        ana_bg = self._renk_tersle('#1e1e1e') if negatif else '#1e1e1e'
        canvas_bg = self._renk_tersle('#111111') if negatif else '#111111'
        cerceve_bg = self._renk_tersle('#444444') if negatif else '#444444'

        try:
            self.container.configure(bg=ana_bg)
            if self.tam_ekran.get():
                self.container.configure(highlightbackground=self._renk_tersle('#222222') if negatif else '#222222')
            if hasattr(self, "oyun_alani") and self.oyun_alani.winfo_exists():
                self.oyun_alani.configure(bg=ana_bg)
            if hasattr(self, "board_holder") and self.board_holder.winfo_exists():
                self.board_holder.configure(bg=ana_bg)
            if hasattr(self, "info_frame") and self.info_frame.winfo_exists():
                self.info_frame.configure(bg=ana_bg)
            if hasattr(self, "canvas") and self.canvas.winfo_exists():
                self.canvas.configure(bg=canvas_bg, highlightbackground=cerceve_bg)
            if hasattr(self, "next_canvas") and self.next_canvas.winfo_exists():
                self.next_canvas.configure(bg=canvas_bg, highlightbackground=cerceve_bg)
            if self.aktif_oyun_ekrani:
                self.sonrakini_ciz(negatif=negatif)
        except Exception:
            pass

    # ==========================================
    # TAM EKRAN (1.5X ÖLÇEK) & GÖRSEL YÜKLEYİCİLER
    # ==========================================
    def _olcek(self):
        return 1.5 if self.tam_ekran.get() else 1.0

    def _px(self, deger):
        return int(round(deger * self._olcek()))

    def _aday_dosya_bul(self, aday_listesi):
        for ad in aday_listesi:
            yol = kaynak_yolu_bul(ad)
            if yol:
                return yol
        return None

    def _master_spark_sprite_bul(self):
        return self._aday_dosya_bul(MASTER_SPARK_SPRITE_ADAYLARI)

    def _philosopher_stone_sprite_bul(self):
        return self._aday_dosya_bul(PHILOSOPHER_STONE_SPRITE_ADAYLARI)

    def _sakuya_watch_sprite_bul(self):
        return self._aday_dosya_bul(SAKUYA_WATCH_SPRITE_ADAYLARI)

    def _sakuya_throw_sprite_bul(self):
        return self._aday_dosya_bul(SAKUYA_THROW_SPRITE_ADAYLARI)

    def _arka_plan_dosyasi_bul(self):
        for ad in ARKA_PLAN_ADAYLARI:
            yol = kaynak_yolu_bul(ad)
            if yol:
                return yol
        spell_dosyalari = {
            s.lower() for s in (
                MASTER_SPARK_SPRITE_ADAYLARI
                + PHILOSOPHER_STONE_SPRITE_ADAYLARI
                + SAKUYA_WATCH_SPRITE_ADAYLARI
                + SAKUYA_THROW_SPRITE_ADAYLARI
            )
        }
        for kok in (UYGULAMA_KLASORU, KAYNAK_KLASORU):
            for alt in ("", "images"):
                taranacak = os.path.join(kok, alt) if alt else kok
                try:
                    for dosya in sorted(os.listdir(taranacak)):
                        if dosya.lower() in spell_dosyalari:
                            continue
                        if dosya.lower().endswith((".jpg", ".jpeg", ".png")):
                            return os.path.join(taranacak, dosya)
                except Exception:
                    pass
        return None

    def _pil_beyaz_kenar_temizle(self, rgba_img):
        w, h = rgba_img.size
        px = rgba_img.load()
        koseler = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
        beyaz_kose = any(
            px[cx, cy][3] > 200 and px[cx, cy][0] >= 235 and px[cx, cy][1] >= 235 and px[cx, cy][2] >= 235
            for cx, cy in koseler
        )
        if not beyaz_kose:
            return rgba_img

        ziyaret = set()
        kuyruk = deque()
        for bx in range(w):
            kuyruk.append((bx, 0))
            kuyruk.append((bx, h - 1))
        for by in range(h):
            kuyruk.append((0, by))
            kuyruk.append((w - 1, by))

        while kuyruk:
            x, y = kuyruk.popleft()
            if (x, y) in ziyaret:
                continue
            ziyaret.add((x, y))
            r, g, b, a = px[x, y]
            if a > 0 and r >= 232 and g >= 232 and b >= 232:
                px[x, y] = (255, 255, 255, 0)
                if x > 0:
                    kuyruk.append((x - 1, y))
                if x < w - 1:
                    kuyruk.append((x + 1, y))
                if y > 0:
                    kuyruk.append((x, y - 1))
                if y < h - 1:
                    kuyruk.append((x, y + 1))
        return rgba_img

    def _tk_photoimage_saydam_olcekle(self, src, hedef_yukseklik=None, hedef_genislik=None, ortak_bbox=None):
        sw, sh = src.width(), src.height()
        matris = [[None] * sw for _ in range(sh)]
        for y in range(sh):
            for x in range(sw):
                if not src.transparency_get(x, y):
                    matris[y][x] = src.get(x, y)

        def beyaz_mi(rgb):
            return rgb is not None and rgb[0] >= 232 and rgb[1] >= 232 and rgb[2] >= 232

        koseler = [(0, 0), (sw - 1, 0), (0, sh - 1), (sw - 1, sh - 1)]
        if any(beyaz_mi(matris[cy][cx]) for cx, cy in koseler):
            ziyaret = set()
            kuyruk = deque()
            for bx in range(sw):
                kuyruk.append((bx, 0))
                kuyruk.append((bx, sh - 1))
            for by in range(sh):
                kuyruk.append((0, by))
                kuyruk.append((sw - 1, by))

            while kuyruk:
                x, y = kuyruk.popleft()
                if (x, y) in ziyaret:
                    continue
                ziyaret.add((x, y))
                if beyaz_mi(matris[y][x]):
                    matris[y][x] = None
                    if x > 0:
                        kuyruk.append((x - 1, y))
                    if x < sw - 1:
                        kuyruk.append((x + 1, y))
                    if y > 0:
                        kuyruk.append((x, y - 1))
                    if y < sh - 1:
                        kuyruk.append((x, y + 1))

        if ortak_bbox is not None:
            min_x, min_y, max_x, max_y = ortak_bbox
        else:
            min_x, min_y, max_x, max_y = sw, sh, -1, -1
            for y in range(sh):
                for x in range(sw):
                    if matris[y][x] is not None:
                        if x < min_x:
                            min_x = x
                        if x > max_x:
                            max_x = x
                        if y < min_y:
                            min_y = y
                        if y > max_y:
                            max_y = y

        if max_x >= min_x and max_y >= min_y:
            kirp_w = max_x - min_x + 1
            kirp_h = max_y - min_y + 1
        else:
            min_x, min_y, kirp_w, kirp_h = 0, 0, sw, sh

        if hedef_genislik is not None and hedef_yukseklik is None:
            yeni_w = max(1, hedef_genislik)
            yeni_h = max(1, int(round(kirp_h * (yeni_w / max(1, kirp_w)))))
        elif hedef_yukseklik is not None and hedef_genislik is None:
            yeni_h = max(1, hedef_yukseklik)
            yeni_w = max(1, int(round(kirp_w * (yeni_h / max(1, kirp_h)))))
        else:
            yeni_w = max(1, hedef_genislik or kirp_w)
            yeni_h = max(1, hedef_yukseklik or kirp_h)

        dst = tk.PhotoImage(width=yeni_w, height=yeni_h)

        for dy in range(yeni_h):
            sy = min_y + min(kirp_h - 1, int(dy * kirp_h / yeni_h))
            satir_renkleri = []
            saydam_x = []
            for dx in range(yeni_w):
                sx = min_x + min(kirp_w - 1, int(dx * kirp_w / yeni_w))
                rgb = matris[sy][sx]
                if rgb is None:
                    satir_renkleri.append("#000000")
                    saydam_x.append(dx)
                else:
                    satir_renkleri.append(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}")
            dst.put("{" + " ".join(satir_renkleri) + "}", to=(0, dy))
            for dx in saydam_x:
                dst.transparency_set(dx, dy, True)

        return (dst, yeni_w, yeni_h)

    def _tekil_sprite_hazirla(self, yol, hedef_yukseklik=None, hedef_genislik=None, negatif=False):
        if not yol or not os.path.exists(yol):
            return None

        anahtar = (yol, hedef_yukseklik, hedef_genislik, negatif)
        if anahtar in self.tekil_sprite_cache:
            return self.tekil_sprite_cache[anahtar]

        if PIL_MEVCUT:
            try:
                img = Image.open(yol).convert("RGBA")
                img = self._pil_beyaz_kenar_temizle(img)
                bbox = img.getbbox()
                if bbox:
                    img = img.crop(bbox)

                if negatif:
                    r, g, b, a = img.split()
                    rgb_inv = ImageOps.invert(Image.merge("RGB", (r, g, b)))
                    r_i, g_i, b_i = rgb_inv.split()
                    img = Image.merge("RGBA", (r_i, g_i, b_i, a))

                if hedef_genislik is not None and hedef_yukseklik is None:
                    yeni_w = max(1, hedef_genislik)
                    yeni_h = max(1, int(round(img.height * (yeni_w / max(1, img.width)))))
                elif hedef_yukseklik is not None and hedef_genislik is None:
                    yeni_h = max(1, hedef_yukseklik)
                    yeni_w = max(1, int(round(img.width * (yeni_h / max(1, img.height)))))
                else:
                    yeni_w = max(1, hedef_genislik or img.width)
                    yeni_h = max(1, hedef_yukseklik or img.height)

                resampling = getattr(Image, "Resampling", Image).NEAREST
                img = img.resize((yeni_w, yeni_h), resampling)
                photo = ImageTk.PhotoImage(img)
                self.tekil_sprite_cache[anahtar] = (photo, yeni_w, yeni_h)
                return self.tekil_sprite_cache[anahtar]
            except Exception:
                pass

        try:
            kaynak_png = yol
            if not yol.lower().endswith(".png"):
                gecici = os.path.join(tempfile.gettempdir(), f"t3t0_sprite_{os.path.basename(yol)}.png")
                if platform.system() == "Windows":
                    ps_cmd = (
                        f"Add-Type -AssemblyName System.Drawing; "
                        f"$src = [System.Drawing.Image]::FromFile('{yol}'); "
                        f"$src.Save('{gecici}', [System.Drawing.Imaging.ImageFormat]::Png); "
                        f"$src.Dispose()"
                    )
                    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif subprocess.call(["which", "ffmpeg"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                    subprocess.run(["ffmpeg", "-y", "-i", yol, gecici], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if os.path.exists(gecici):
                    kaynak_png = gecici

            src = tk.PhotoImage(file=kaynak_png)
            sonuc = self._tk_photoimage_saydam_olcekle(src, hedef_yukseklik=hedef_yukseklik, hedef_genislik=hedef_genislik)
            self.tekil_sprite_cache[anahtar] = sonuc
            return sonuc
        except Exception:
            return None

    def _master_spark_sprite_hazirla(self, hedef_yukseklik):
        return self._tekil_sprite_hazirla(self._master_spark_sprite_bul(), hedef_yukseklik=hedef_yukseklik)

    def _sakuya_watch_sprite_hazirla(self, hedef_yukseklik, negatif=False):
        return self._tekil_sprite_hazirla(
            self._sakuya_watch_sprite_bul(),
            hedef_yukseklik=hedef_yukseklik,
            negatif=negatif,
        )

    def _sakuya_throw_sprite_hazirla(self, hedef_yukseklik):
        return self._tekil_sprite_hazirla(self._sakuya_throw_sprite_bul(), hedef_yukseklik=hedef_yukseklik)

    def _philosopher_stone_kareleri_hazirla(self, hedef_yukseklik):
        yol = self._philosopher_stone_sprite_bul()
        if not yol:
            return None

        anahtar = (yol, hedef_yukseklik)
        if anahtar in self.ps_frames_cache:
            return self.ps_frames_cache[anahtar]

        if PIL_MEVCUT:
            try:
                img = Image.open(yol)
                ham_kareler = []
                for frame in ImageSequence.Iterator(img):
                    rgba = self._pil_beyaz_kenar_temizle(frame.convert("RGBA"))
                    ham_kareler.append(rgba)

                if ham_kareler:
                    birlesik_bbox = None
                    for kare in ham_kareler:
                        b = kare.getbbox()
                        if b:
                            if birlesik_bbox is None:
                                birlesik_bbox = list(b)
                            else:
                                birlesik_bbox[0] = min(birlesik_bbox[0], b[0])
                                birlesik_bbox[1] = min(birlesik_bbox[1], b[1])
                                birlesik_bbox[2] = max(birlesik_bbox[2], b[2])
                                birlesik_bbox[3] = max(birlesik_bbox[3], b[3])

                    resampling = getattr(Image, "Resampling", Image).NEAREST
                    hazir_kareler = []
                    for kare in ham_kareler:
                        if birlesik_bbox:
                            kare = kare.crop(tuple(birlesik_bbox))
                        oran = hedef_yukseklik / max(1, kare.height)
                        yeni_w = max(1, int(round(kare.width * oran)))
                        kare = kare.resize((yeni_w, hedef_yukseklik), resampling)
                        hazir_kareler.append((ImageTk.PhotoImage(kare), yeni_w, hedef_yukseklik))

                    self.ps_frames_cache[anahtar] = hazir_kareler
                    return hazir_kareler
            except Exception:
                pass

        try:
            hazir_kareler = []
            if yol.lower().endswith(".gif"):
                idx = 0
                while idx < 60:
                    try:
                        src = tk.PhotoImage(file=yol, format=f"gif -index {idx}")
                        hazir_kareler.append(self._tk_photoimage_saydam_olcekle(src, hedef_yukseklik=hedef_yukseklik))
                        idx += 1
                    except Exception:
                        break
            else:
                src = tk.PhotoImage(file=yol)
                hazir_kareler.append(self._tk_photoimage_saydam_olcekle(src, hedef_yukseklik=hedef_yukseklik))

            if hazir_kareler:
                self.ps_frames_cache[anahtar] = hazir_kareler
                return hazir_kareler
        except Exception:
            pass

        return None

    def _arka_plan_yeniden_ciz(self, event=None):
        w = self.bg_canvas.winfo_width()
        h = self.bg_canvas.winfo_height()
        if w <= 1 or h <= 1:
            return

        if not self.tam_ekran.get():
            self.bg_canvas.delete("bg_img")
            self.bg_cache_key = None
            self.bg_canvas.configure(bg='#1e1e1e')
            return

        bg_yol = self._arka_plan_dosyasi_bul()
        if not bg_yol:
            self.bg_canvas.delete("bg_img")
            self.bg_canvas.configure(bg='#2b3a4a')
            return

        yeni_key = (bg_yol, w, h)
        if self.bg_cache_key == yeni_key and self.bg_photo is not None:
            return

        if PIL_MEVCUT:
            try:
                img = Image.open(bg_yol)
                oran = max(w / img.width, h / img.height)
                yeni_w = int(round(img.width * oran))
                yeni_h = int(round(img.height * oran))
                resampling = getattr(Image, "Resampling", Image).LANCZOS
                img = img.resize((yeni_w, yeni_h), resampling)
                self.bg_photo = ImageTk.PhotoImage(img)
                self.bg_cache_key = yeni_key
                self.bg_canvas.delete("bg_img")
                self.bg_canvas.create_image(w // 2, h // 2, image=self.bg_photo, anchor="center", tags="bg_img")
                return
            except Exception:
                pass

        try:
            gecici_png = os.path.join(tempfile.gettempdir(), f"t3t0_bg_{w}x{h}.png")
            if not os.path.exists(gecici_png):
                if platform.system() == "Windows":
                    ps_cmd = (
                        f"Add-Type -AssemblyName System.Drawing; "
                        f"$src = [System.Drawing.Image]::FromFile('{bg_yol}'); "
                        f"$oran = [Math]::Max({w} / $src.Width, {h} / $src.Height); "
                        f"$nw = [int][Math]::Round($src.Width * $oran); "
                        f"$nh = [int][Math]::Round($src.Height * $oran); "
                        f"$bmp = New-Object System.Drawing.Bitmap($nw, $nh); "
                        f"$g = [System.Drawing.Graphics]::FromImage($bmp); "
                        f"$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic; "
                        f"$g.DrawImage($src, 0, 0, $nw, $nh); "
                        f"$bmp.Save('{gecici_png}', [System.Drawing.Imaging.ImageFormat]::Png); "
                        f"$g.Dispose(); $bmp.Dispose(); $src.Dispose()"
                    )
                    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    if subprocess.call(["which", "ffmpeg"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                        vf = f"scale='if(gt(iw/ih,{w}/{h}),-1,{w})':'if(gt(iw/ih,{w}/{h}),{h},-1)'"
                        subprocess.run(["ffmpeg", "-y", "-i", bg_yol, "-vf", vf, gecici_png], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    elif subprocess.call(["which", "magick"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
                        subprocess.run(["magick", bg_yol, "-resize", f"{w}x{h}^", gecici_png], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            hedef_dosya = gecici_png if os.path.exists(gecici_png) else bg_yol
            self.bg_photo = tk.PhotoImage(file=hedef_dosya)
            self.bg_cache_key = yeni_key
            self.bg_canvas.delete("bg_img")
            self.bg_canvas.create_image(w // 2, h // 2, image=self.bg_photo, anchor="center", tags="bg_img")
        except Exception:
            self.bg_canvas.configure(bg='#2b3a4a')

    def pencere_boyutunu_guncelle(self):
        self.root.update_idletasks()
        if self.tam_ekran.get():
            self.root.attributes("-fullscreen", True)
            self.container.configure(bg='#1e1e1e', highlightbackground="#222222", highlightthickness=3)
        else:
            self.root.attributes("-fullscreen", False)
            self.container.configure(bg='#1e1e1e', highlightthickness=0)
            req_w = self.container.winfo_reqwidth()
            req_h = self.container.winfo_reqheight()
            ekran_w = self.root.winfo_screenwidth()
            ekran_h = self.root.winfo_screenheight()
            x = max(0, (ekran_w - req_w) // 2)
            y = max(0, (ekran_h - req_h) // 2)
            self.root.geometry(f"{req_w}x{req_h}+{x}+{y}")
        self.root.after(20, self._arka_plan_yeniden_ciz)

    def tam_ekran_degistir(self, yeni_durum):
        self.tam_ekran.set(yeni_durum)

        if self.aktif_oyun_ekrani:
            self.oyun_arayuzunu_olustur()
            self.pencere_boyutunu_guncelle()
            if self.pause_ayarlari_acik:
                self.pause_ayarlar_ac()
            elif self.duraklatildi:
                self.pause_menusu_goster()
            return

        if self.mevcut_ekran == "ana_menu":
            self.ana_menuyu_goster()
        elif self.mevcut_ekran == "modlar":
            self.modlar_menusu()
        elif self.mevcut_ekran == "ayarlar":
            self.ayarlar_menusu(oyundan_geldi=False)
        elif self.mevcut_ekran == "skorlar":
            self.skor_tablosu_menusu()

    def ekrani_temizle(self):
        if self.dongu_id:
            self.root.after_cancel(self.dongu_id)
            self.dongu_id = None
        if self.zamanlayici_id:
            self.root.after_cancel(self.zamanlayici_id)
            self.zamanlayici_id = None
        if self.combo_temizle_id:
            self.root.after_cancel(self.combo_temizle_id)
            self.combo_temizle_id = None
        if self.sarsinti_id:
            self.root.after_cancel(self.sarsinti_id)
            self.sarsinti_id = None
        if self.kirilma_anim_id:
            self.root.after_cancel(self.kirilma_anim_id)
            self.kirilma_anim_id = None
        self.sarsinti_aktif = False
        self.kirilma_parcalari = []
        self.kirilma_catlaklari = []
        self.kirilma_kaynak_hucreler = []
        self.sakuya_zaman_intro_adimi = 0
        self.za_warudo_tema_aktif = False
        self.pause_overlay = None
        self.pause_ayarlari_acik = False
        self.aktif_oyun_ekrani = False
        self.tuslari_coz()
        for scroll_ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.unbind_all(scroll_ev)
        for widget in self.container.winfo_children():
            widget.destroy()

    def tuslari_coz(self):
        for tus in (
            "<Left>", "<Right>", "<Down>", "<Up>", "<space>",
            "<p>", "<P>", "<z>", "<Z>", "<x>", "<X>", "<c>", "<C>",
            "<r>", "<R>", "<Escape>"
        ):
            self.root.unbind(tus)

    # ==========================================
    # 1. ANA MENÜ
    # ==========================================
    def ana_menuyu_goster(self):
        self.ekrani_temizle()
        self.mevcut_ekran = "ana_menu"
        self.container.configure(bg='#1e1e1e', padx=self._px(20), pady=self._px(20))

        self.ses_yoneticisi.dosyalari_tara()
        self.ses_yoneticisi.muzik_baslat(self.ses_yoneticisi.bulunan_dosyalar.get("menu_music"), sifirla=True)

        tk.Label(
            self.container, text=OYUN_BASLIGI, font=("Arial", self._px(32), "bold"),
            fg="#00F0F0", bg="#1e1e1e"
        ).pack(pady=(self._px(10), self._px(30)))

        buton_stili = {
            "font": ("Arial", self._px(13), "bold"),
            "width": 20,
            "pady": self._px(8),
            "bg": "#2d2d2d",
            "fg": "white",
            "activebackground": "#444444",
            "activeforeground": "#00F0F0",
            "bd": 0,
            "cursor": "hand2"
        }

        tk.Button(self.container, text="MODLAR", command=self.modlar_menusu, **buton_stili).pack(pady=self._px(6))
        tk.Button(self.container, text="AYARLAR", command=lambda: self.ayarlar_menusu(oyundan_geldi=False), **buton_stili).pack(pady=self._px(6))
        tk.Button(self.container, text="SKOR TABLOSU", command=self.skor_tablosu_menusu, **buton_stili).pack(pady=self._px(6))
        tk.Button(
            self.container, text="ÇIKIŞ", command=self.cikis_trolu,
            font=("Arial", self._px(13), "bold"), width=20, pady=self._px(8),
            bg="#4a1c1c", fg="#ff6b6b", activebackground="#6e2626",
            activeforeground="white", bd=0, cursor="hand2"
        ).pack(pady=(self._px(20), self._px(10)))

        self.pencere_boyutunu_guncelle()

    # ==========================================
    # MOD SEÇİM EKRANI
    # ==========================================
    def modlar_menusu(self):
        self.ekrani_temizle()
        self.mevcut_ekran = "modlar"
        self.container.configure(bg='#1e1e1e', padx=self._px(20), pady=self._px(20))

        tk.Label(
            self.container, text="OYUN MODU SEÇ", font=("Arial", self._px(20), "bold"),
            fg="#F0A000", bg="#1e1e1e"
        ).pack(pady=(self._px(10), self._px(20)))

        modlar = [
            ("40 SATIR (SPRINT)", "40 satırı en hızlı şekilde temizle", "40_satir"),
            ("4 DAKİKA (ULTRA)", "4 dakikada en fazla satırı temizle", "4_dakika"),
            ("SINIRSIZ (MARATHON)", "Klasik sonsuz Tetris deneyimi", "sinirsiz"),
        ]

        for baslik, aciklama, mod_kodu in modlar:
            btn_frame = tk.Frame(self.container, bg="#2d2d2d", padx=self._px(15), pady=self._px(10), cursor="hand2")
            btn_frame.pack(fill="x", pady=self._px(6))

            lbl1 = tk.Label(btn_frame, text=baslik, font=("Arial", self._px(12), "bold"), fg="#00F0F0", bg="#2d2d2d")
            lbl1.pack(anchor="w")
            lbl2 = tk.Label(btn_frame, text=aciklama, font=("Arial", self._px(9)), fg="#cccccc", bg="#2d2d2d")
            lbl2.pack(anchor="w")

            for w in (btn_frame, lbl1, lbl2):
                w.bind("<Button-1>", lambda e, m=mod_kodu: self.oyunu_baslat(m))

        tk.Button(
            self.container, text="← ANA MENÜ", command=self.ana_menuyu_goster,
            font=("Arial", self._px(11), "bold"), bg="#333333", fg="white", bd=0,
            pady=self._px(6), padx=self._px(15), cursor="hand2"
        ).pack(pady=(self._px(20), 0))

        self.pencere_boyutunu_guncelle()

    # ==========================================
    # 2. AYARLAR EKRANI (SES EFEKTLERİ + MÜZİK PANELİ)
    # ==========================================
    def ayarlar_menusu(self, oyundan_geldi=False, donus_callback=None):
        self.ses_yoneticisi.dosyalari_tara()

        if oyundan_geldi:
            if hasattr(self, "oyun_alani") and self.oyun_alani.winfo_exists():
                self.oyun_alani.pack_forget()
            hedef_alan = tk.Frame(self.container, bg='#1e1e1e', padx=self._px(10), pady=self._px(10))
            hedef_alan.pack()
        else:
            self.ekrani_temizle()
            self.mevcut_ekran = "ayarlar"
            self.container.configure(bg='#1e1e1e', padx=self._px(20), pady=self._px(20))
            hedef_alan = self.container

        tk.Label(
            hedef_alan, text="AYARLAR", font=("Arial", self._px(20), "bold"),
            fg="#00F0F0", bg="#1e1e1e"
        ).pack(pady=(self._px(4), self._px(10)))

        # Üst Bar: Ekran Ayarı
        ekran_kutusu = tk.Frame(hedef_alan, bg="#252525", padx=self._px(15), pady=self._px(8))
        ekran_kutusu.pack(fill="x", pady=(0, self._px(8)))

        tk.Checkbutton(
            ekran_kutusu, text="Tam Ekran Modu (1.5x Boyut) [F11]",
            variable=self.tam_ekran,
            command=lambda: self.tam_ekran_degistir(self.tam_ekran.get()),
            font=("Arial", self._px(10), "bold"), bg="#252525", fg="#00F0F0",
            activebackground="#252525", activeforeground="#00F0F0",
            selectcolor="#111111", cursor="hand2"
        ).pack(anchor="w")

        # İki Sütunlu Ses Ayarları: Sol = Ses Efektleri | Sağ = Müzik
        ses_panelleri = tk.Frame(hedef_alan, bg="#1e1e1e")
        ses_panelleri.pack(fill="x", pady=self._px(4))
        ses_panelleri.grid_columnconfigure(0, weight=1, uniform="ses_kolon")
        ses_panelleri.grid_columnconfigure(1, weight=1, uniform="ses_kolon")

        # ------------------------------------------
        # SOL PANEL: SES EFEKTLERİ
        # ------------------------------------------
        sfx_panel = tk.Frame(
            ses_panelleri, bg="#252525",
            highlightthickness=self._px(1), highlightbackground="#00F0F0",
            padx=self._px(14), pady=self._px(12)
        )
        sfx_panel.grid(row=0, column=0, sticky="nsew", padx=(0, self._px(6)))

        tk.Label(
            sfx_panel, text="SES EFEKTLERİ",
            font=("Arial", self._px(12), "bold"), fg="#00F0F0", bg="#252525"
        ).pack(anchor="w", pady=(0, self._px(6)))

        tk.Checkbutton(
            sfx_panel, text="Ses Efektleri Açık",
            variable=self.ses_acik, state="normal",
            font=("Arial", self._px(10), "bold"), bg="#252525", fg="white",
            activebackground="#252525", activeforeground="white",
            selectcolor="#111111", cursor="hand2"
        ).pack(anchor="w", pady=(0, self._px(8)))

        sfx_liste = tk.Frame(sfx_panel, bg="#111111", padx=self._px(10), pady=self._px(8))
        sfx_liste.pack(fill="x", pady=(0, self._px(8)))

        tk.Label(
            sfx_liste, text="Kayıtlı Efektler:",
            font=("Arial", self._px(9), "bold"), fg="#00F0F0", bg="#111111"
        ).pack(anchor="w", pady=(0, self._px(4)))

        etiketler = {
            "startup": "Açılış Sesi",
            "drop": "Blok Temas",
            "clear": "Satır/Kombo",
            "tetris": "4'lü Tetris",
            "master_spark": "Master Spark (Z)",
            "philosopher_stone": "Spell Card (X)",
            "sakuya_stop": "Zaman Durdurma (C)",
            "sakuya_knife": "Bıçak Atışı (C)",
        }

        for tur, ad in etiketler.items():
            yol = self.ses_yoneticisi.bulunan_dosyalar.get(tur)
            if yol:
                dosya_ad = os.path.basename(yol)
                if len(dosya_ad) > 18:
                    dosya_ad = dosya_ad[:8] + "..." + dosya_ad[-7:]
                metin = f"✔ {ad}: {dosya_ad}"
                renk = "#00F000"
            else:
                metin = f"✘ {ad}: Bulunamadı"
                renk = "#ff6b6b"
            tk.Label(
                sfx_liste, text=metin,
                font=("Courier", self._px(8)), fg=renk, bg="#111111"
            ).pack(anchor="w", pady=self._px(1))

        sfx_test_row1 = tk.Frame(sfx_panel, bg="#252525")
        sfx_test_row1.pack(fill="x", pady=(self._px(4), 0))

        tk.Button(
            sfx_test_row1, text="🔊 GENEL",
            command=self.sesleri_test_et,
            font=("Arial", self._px(8), "bold"), bg="#161616", fg="#00F0F0",
            bd=0, pady=self._px(5), padx=self._px(6), cursor="hand2"
        ).pack(side="left", padx=(0, self._px(3)))

        tk.Button(
            sfx_test_row1, text="🎵 KOMBO",
            command=self.kombo_test_et,
            font=("Arial", self._px(8), "bold"), bg="#161616", fg="#F0F000",
            bd=0, pady=self._px(5), padx=self._px(6), cursor="hand2"
        ).pack(side="left", padx=(0, self._px(3)))

        tk.Button(
            sfx_test_row1, text="⚡ Z (M.SPARK)",
            command=self.master_spark_test_et,
            font=("Arial", self._px(8), "bold"), bg="#161616", fg="#FF66CC",
            bd=0, pady=self._px(5), padx=self._px(6), cursor="hand2"
        ).pack(side="left")

        sfx_test_row2 = tk.Frame(sfx_panel, bg="#252525")
        sfx_test_row2.pack(fill="x", pady=(self._px(3), 0))

        tk.Button(
            sfx_test_row2, text="⏱ C (STOP)",
            command=self.sakuya_stop_test_et,
            font=("Arial", self._px(8), "bold"), bg="#161616", fg="#99CCFF",
            bd=0, pady=self._px(5), padx=self._px(6), cursor="hand2"
        ).pack(side="left", padx=(0, self._px(3)))

        tk.Button(
            sfx_test_row2, text="🗡️ C (BIÇAK)",
            command=self.sakuya_knife_test_et,
            font=("Arial", self._px(8), "bold"), bg="#161616", fg="#E8F4FF",
            bd=0, pady=self._px(5), padx=self._px(6), cursor="hand2"
        ).pack(side="left")

        # ------------------------------------------
        # SAĞ PANEL: MÜZİK (%0 KAPALI - %100 MAX, %10 ADIM)
        # ------------------------------------------
        muzik_panel = tk.Frame(
            ses_panelleri, bg="#252525",
            highlightthickness=self._px(1), highlightbackground="#F0A000",
            padx=self._px(14), pady=self._px(12)
        )
        muzik_panel.grid(row=0, column=1, sticky="nsew", padx=(self._px(6), 0))

        tk.Label(
            muzik_panel, text="MÜZİK",
            font=("Arial", self._px(12), "bold"), fg="#F0A000", bg="#252525"
        ).pack(anchor="w", pady=(0, self._px(6)))

        tk.Label(
            muzik_panel, text="Müzik Ses Seviyesi:",
            font=("Arial", self._px(9), "bold"), fg="white", bg="#252525"
        ).pack(anchor="w", pady=(0, self._px(6)))

        kontrol_kutusu = tk.Frame(muzik_panel, bg="#111111", padx=self._px(10), pady=self._px(10))
        kontrol_kutusu.pack(fill="x", pady=(0, self._px(8)))

        stepper_row = tk.Frame(kontrol_kutusu, bg="#111111")
        stepper_row.pack()

        seviye_lbl = tk.Label(
            stepper_row, text="", width=11,
            font=("Courier", self._px(12), "bold"),
            fg="#00F0F0", bg="#1a1a1a", pady=self._px(5)
        )

        bar_lbl = tk.Label(
            kontrol_kutusu, text="",
            font=("Courier", self._px(10), "bold"),
            fg="#F0A000", bg="#111111"
        )

        def muzik_gorunum_guncelle():
            sv = self.ses_yoneticisi.muzik_seviyesi
            if sv == 0:
                seviye_lbl.config(text="%0 KAPALI", fg="#ff6b6b")
            else:
                seviye_lbl.config(text=f"%{sv}", fg="#00F0F0")

            dolu = sv // 10
            bos = 10 - dolu
            bar_lbl.config(
                text="[" + ("■" * dolu) + ("·" * bos) + "]",
                fg="#666666" if sv == 0 else "#F0A000"
            )

        def muzik_degistir(fark):
            yeni = self.ses_yoneticisi.muzik_seviyesi + fark
            self.ses_yoneticisi.muzik_seviye_ayarla(yeni)
            if self.ses_yoneticisi.muzik_seviyesi > 0 and not self.ses_yoneticisi.muzik_caliyor:
                hedef_yol = self.ses_yoneticisi.istenen_muzik_yolu or self.ses_yoneticisi.bulunan_dosyalar.get("menu_music")
                self.ses_yoneticisi.muzik_baslat(hedef_yol, sifirla=False)
            muzik_gorunum_guncelle()

        tk.Button(
            stepper_row, text="◀",
            command=lambda: muzik_degistir(-10),
            font=("Arial", self._px(12), "bold"),
            width=3, pady=self._px(3),
            bg="#2d2d2d", fg="white",
            activebackground="#444444", activeforeground="#F0A000",
            bd=0, cursor="hand2"
        ).pack(side="left", padx=(0, self._px(6)))

        seviye_lbl.pack(side="left")

        tk.Button(
            stepper_row, text="▶",
            command=lambda: muzik_degistir(10),
            font=("Arial", self._px(12), "bold"),
            width=3, pady=self._px(3),
            bg="#2d2d2d", fg="white",
            activebackground="#444444", activeforeground="#F0A000",
            bd=0, cursor="hand2"
        ).pack(side="left", padx=(self._px(6), 0))

        bar_lbl.pack(pady=(self._px(6), 0))
        muzik_gorunum_guncelle()

        menu_m_lbl = tk.Label(muzik_panel, text="", font=("Courier", self._px(8)), bg="#252525")
        menu_m_lbl.pack(anchor="w", pady=(self._px(1), 0))

        dort_dk_m_lbl = tk.Label(muzik_panel, text="", font=("Courier", self._px(8)), bg="#252525")
        dort_dk_m_lbl.pack(anchor="w", pady=(self._px(1), 0))

        normal_m_lbl = tk.Label(muzik_panel, text="", font=("Courier", self._px(8)), bg="#252525")
        normal_m_lbl.pack(anchor="w", pady=(self._px(1), 0))

        gameover_m_lbl = tk.Label(muzik_panel, text="", font=("Courier", self._px(8)), bg="#252525")
        gameover_m_lbl.pack(anchor="w", pady=(self._px(1), 0))

        def sarki_etiketlerini_guncelle():
            for lbl, m_anahtar, m_baslik, m_beklenen in (
                (menu_m_lbl, "menu_music", "Ana Menü", "Main Menu"),
                (dort_dk_m_lbl, "4dk_music", "4 Dakika", "Coconut Mall"),
                (normal_m_lbl, "normal_music", "40S/Sınırsız", "Dosya yok"),
                (gameover_m_lbl, "gameover_music", "Oyun Sonu", "Game Over"),
            ):
                m_yol = self.ses_yoneticisi.bulunan_dosyalar.get(m_anahtar)
                if m_yol:
                    m_ad = os.path.basename(m_yol)
                    if len(m_ad) > 20:
                        m_ad = m_ad[:9] + "..." + m_ad[-8:]
                    lbl.config(text=f"✔ {m_baslik}: {m_ad}", fg="#00F000")
                else:
                    lbl.config(text=f"✘ {m_baslik}: {m_beklenen}", fg="#ff6b6b")

        def sarkilari_degistir_tiklandi():
            self.ses_yoneticisi.sarkilari_yer_degistir()
            sarki_etiketlerini_guncelle()
            if oyundan_geldi and self.oyun_modu == "4_dakika":
                yeni_yol = self.ses_yoneticisi.bulunan_dosyalar.get("4dk_music")
                self.ses_yoneticisi.muzik_baslat(yeni_yol, sifirla=True)
                self._4dk_muzik_durumu_guncelle()
            elif not oyundan_geldi:
                yeni_yol = self.ses_yoneticisi.bulunan_dosyalar.get("menu_music")
                self.ses_yoneticisi.muzik_baslat(yeni_yol, sifirla=True)

        sarki_etiketlerini_guncelle()

        tk.Button(
            muzik_panel, text="⇄ ŞARKILARIN YERİNİ DEĞİŞTİR",
            command=sarkilari_degistir_tiklandi,
            font=("Arial", self._px(8), "bold"), bg="#161616", fg="#F0A000",
            bd=0, pady=self._px(4), padx=self._px(8), cursor="hand2"
        ).pack(anchor="w", pady=(self._px(5), 0))

        if not oyundan_geldi:
            self.root.bind("<Left>", lambda e: muzik_degistir(-10))
            self.root.bind("<Right>", lambda e: muzik_degistir(10))

        # Alt Bilgi: Algılanan Görseller (Kompakt 2 Sütun)
        gorsel_kutusu = tk.Frame(hedef_alan, bg="#111111", padx=self._px(12), pady=self._px(8))
        gorsel_kutusu.pack(fill="x", pady=(self._px(6), 0))

        tk.Label(
            gorsel_kutusu, text="Algılanan Görseller:",
            font=("Arial", self._px(9), "bold"), fg="#F0A000", bg="#111111"
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, self._px(3)))

        gorsel_kontrolleri = [
            ("Master Spark", self._master_spark_sprite_bul()),
            ("Philosopher's Stone", self._philosopher_stone_sprite_bul()),
            ("Sakuya (Saat)", self._sakuya_watch_sprite_bul()),
            ("Sakuya (Atış)", self._sakuya_throw_sprite_bul()),
            ("Arka Plan", self._arka_plan_dosyasi_bul()),
        ]
        for idx, (etiket, yol) in enumerate(gorsel_kontrolleri):
            r = (idx // 2) + 1
            c = idx % 2
            if yol:
                ad_kisa = os.path.basename(yol)
                if len(ad_kisa) > 18:
                    ad_kisa = ad_kisa[:8] + "..." + ad_kisa[-7:]
                metin = f"✔ {etiket}: {ad_kisa}"
                renk = "#00F000"
            else:
                metin = f"✘ {etiket}: Yok"
                renk = "#ff6b6b"
            tk.Label(
                gorsel_kutusu, text=metin,
                font=("Courier", self._px(8)), fg=renk, bg="#111111"
            ).grid(row=r, column=c, sticky="w", padx=(0, self._px(14)), pady=self._px(1))

        def geri_don():
            if oyundan_geldi:
                hedef_alan.destroy()
                if hasattr(self, "oyun_alani") and self.oyun_alani.winfo_exists():
                    self.oyun_alani.pack()
                if donus_callback:
                    donus_callback()
                self.pencere_boyutunu_guncelle()
            else:
                self.ana_menuyu_goster()

        geri_metin = "← PAUSE MENÜSÜNE DÖN" if oyundan_geldi else "← ANA MENÜ"
        tk.Button(
            hedef_alan, text=geri_metin, command=geri_don,
            font=("Arial", self._px(11), "bold"), bg="#333333", fg="white", bd=0,
            pady=self._px(6), padx=self._px(15), cursor="hand2"
        ).pack(pady=(self._px(12), 0))

        self.pencere_boyutunu_guncelle()

    def sesleri_test_et(self):
        self.ses_yoneticisi.dosyalari_tara()
        self.ses_yoneticisi.dusme_oynat()
        self.root.after(450, lambda: self.ses_yoneticisi.oynat(1))
        self.root.after(950, self.ses_yoneticisi.tetris_oynat)

    def kombo_test_et(self):
        self.ses_yoneticisi.dosyalari_tara()
        for i in range(1, 8):
            self.root.after((i - 1) * 320, lambda c=i: self.ses_yoneticisi.oynat(c))

    def master_spark_test_et(self):
        self.ses_yoneticisi.dosyalari_tara()
        self.ses_yoneticisi.master_spark_oynat()

    def sakuya_stop_test_et(self):
        self.ses_yoneticisi.dosyalari_tara()
        self.ses_yoneticisi.sakuya_stop_oynat()

    def sakuya_knife_test_et(self):
        self.ses_yoneticisi.dosyalari_tara()
        self.ses_yoneticisi.sakuya_knife_oynat()

    # ==========================================
    # 3. SKOR TABLOSU YÖNETİMİ
    # ==========================================
    def skorlari_yukle(self):
        if not os.path.exists(SKOR_DOSYASI):
            return []
        try:
            with open(SKOR_DOSYASI, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _mod_skor_sirala_anahtari(self, kayit):
        mod = kayit.get("mod")
        if mod == "4_dakika":
            return (kayit.get("satir", 0), kayit.get("skor", 0))
        return (kayit.get("skor", 0), kayit.get("satir", 0))

    def skor_kaydet(self, isim, mod, skor, satir, sure_str):
        skorlar = self.skorlari_yukle()
        skorlar.append({
            "isim": isim.upper()[:3],
            "mod": mod,
            "skor": skor,
            "satir": satir,
            "sure": sure_str
        })
        # Her oyun modunun kendi ilk skorlarını koru
        gruplar = {}
        for kayit in skorlar:
            gruplar.setdefault(kayit.get("mod", "sinirsiz"), []).append(kayit)

        yeni_skorlar = []
        for mod_adi in ("40_satir", "4_dakika", "sinirsiz"):
            mod_listesi = gruplar.pop(mod_adi, [])
            mod_listesi.sort(key=self._mod_skor_sirala_anahtari, reverse=True)
            yeni_skorlar.extend(mod_listesi)
        for mod_listesi in gruplar.values():
            mod_listesi.sort(key=self._mod_skor_sirala_anahtari, reverse=True)
            yeni_skorlar.extend(mod_listesi)

        with open(SKOR_DOSYASI, "w", encoding="utf-8") as f:
            json.dump(yeni_skorlar, f, ensure_ascii=False, indent=2)

    def skor_tablosu_menusu(self, filtre_mod=None):
        self.ekrani_temizle()
        self.mevcut_ekran = "skorlar"
        self.container.configure(bg='#1e1e1e', padx=self._px(20), pady=self._px(20))

        mod_tanimlari = [
            ("40_satir", "40 SATIR", "#00F000"),
            ("4_dakika", "4 DAKİKA", "#F0A000"),
            ("sinirsiz", "SINIRSIZ", "#00F0F0"),
        ]
        secili_modlar = [m for m in mod_tanimlari if filtre_mod is None or m[0] == filtre_mod]
        if not secili_modlar:
            secili_modlar = mod_tanimlari

        ana_baslik = "SKOR TABLOSU" if filtre_mod is None else f"{secili_modlar[0][1]} SKORLARI"
        tk.Label(
            self.container, text=ana_baslik, font=("Arial", self._px(20), "bold"),
            fg="#F0F000", bg="#1e1e1e"
        ).pack(pady=(self._px(6), self._px(10)))

        skorlar = self.skorlari_yukle()

        dis_cerceve = tk.Frame(self.container, bg="#1e1e1e")
        dis_cerceve.pack(fill="both", expand=True)

        scroll_canvas = tk.Canvas(
            dis_cerceve,
            width=self._px(450),
            height=self._px(320),
            bg="#1e1e1e",
            highlightthickness=0,
            bd=0
        )
        scrollbar = tk.Scrollbar(dis_cerceve, orient="vertical", command=scroll_canvas.yview)
        scroll_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        scroll_canvas.pack(side="left", fill="both", expand=True)

        icerik_frame = tk.Frame(scroll_canvas, bg="#1e1e1e")
        icerik_pencere = scroll_canvas.create_window((0, 0), window=icerik_frame, anchor="nw")

        def _scroll_bolgesi_guncelle(event=None):
            if scroll_canvas.winfo_exists():
                scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))

        def _canvas_genislik_guncelle(event):
            if scroll_canvas.winfo_exists():
                scroll_canvas.itemconfigure(icerik_pencere, width=event.width)

        icerik_frame.bind("<Configure>", _scroll_bolgesi_guncelle)
        scroll_canvas.bind("<Configure>", _canvas_genislik_guncelle)

        def _mouse_scroll(event):
            if not scroll_canvas.winfo_exists() or self.mevcut_ekran != "skorlar":
                return
            ilk, son = scroll_canvas.yview()
            if ilk <= 0.0 and son >= 1.0:
                return
            if getattr(event, "num", None) == 4:
                scroll_canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                scroll_canvas.yview_scroll(1, "units")
            elif getattr(event, "delta", 0):
                adim = -1 if event.delta > 0 else 1
                scroll_canvas.yview_scroll(adim, "units")

        self.root.bind_all("<MouseWheel>", _mouse_scroll)
        self.root.bind_all("<Button-4>", _mouse_scroll)
        self.root.bind_all("<Button-5>", _mouse_scroll)

        sira_renkleri = ["#FFD700", "#C0C0C0", "#CD7F32"]
        baslik = f"{'#':<4} {'İSİM':<6} {'SATIR':<7} {'SKOR':<10} {'SÜRE'}"

        for mod_kodu, mod_baslik, vurgu_renk in secili_modlar:
            mod_skorlari = [k for k in skorlar if k.get("mod") == mod_kodu]
            mod_skorlari.sort(key=self._mod_skor_sirala_anahtari, reverse=True)

            kart = tk.Frame(
                icerik_frame, bg="#111111",
                highlightthickness=self._px(1), highlightbackground=vurgu_renk,
                padx=self._px(14), pady=self._px(10)
            )
            kart.pack(fill="x", padx=(0, self._px(8)), pady=self._px(6))

            tk.Label(
                kart, text=mod_baslik,
                font=("Arial", self._px(12), "bold"), fg=vurgu_renk, bg="#111111"
            ).pack(anchor="w", pady=(0, self._px(4)))

            tk.Label(
                kart, text=baslik,
                font=("Courier", self._px(10), "bold"), fg="#aaaaaa", bg="#111111"
            ).pack(anchor="w")
            tk.Label(
                kart, text="-" * 39,
                font=("Courier", self._px(10)), fg="#333333", bg="#111111"
            ).pack(anchor="w")

            if not mod_skorlari:
                tk.Label(
                    kart, text="Henüz bu modda kaydedilmiş skor yok.",
                    font=("Arial", self._px(9)), fg="#777777", bg="#111111"
                ).pack(anchor="w", pady=self._px(4))
            else:
                for idx, kayit in enumerate(mod_skorlari, start=1):
                    satir_txt = (
                        f"{idx:<4} {kayit.get('isim', '---'):<6} "
                        f"{kayit.get('satir', 0):<7} {kayit.get('skor', 0):<10} "
                        f"{kayit.get('sure', '-')}"
                    )
                    satir_renk = sira_renkleri[idx - 1] if idx <= 3 else "white"
                    tk.Label(
                        kart, text=satir_txt,
                        font=("Courier", self._px(10), "bold" if idx == 1 else "normal"),
                        fg=satir_renk, bg="#111111"
                    ).pack(anchor="w", pady=self._px(2))

        scroll_canvas.update_idletasks()
        scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))

        tk.Button(
            self.container, text="← ANA MENÜ", command=self.ana_menuyu_goster,
            font=("Arial", self._px(11), "bold"), bg="#333333", fg="white", bd=0,
            pady=self._px(6), padx=self._px(15), cursor="hand2"
        ).pack(pady=(self._px(15), 0))

        self.pencere_boyutunu_guncelle()

    # ==========================================
    # 4. SONSUZ ÇIKIŞ TROLÜ
    # ==========================================
    def cikis_trolu(self):
        emin_sayisi = 1
        while True:
            if emin_sayisi == 1:
                mesaj = "Çıkmak istediğinden emin misin?"
            else:
                tekrar = " ".join(["EMİN"] * emin_sayisi)
                mesaj = f"{tekrar} MİSİN?!"

            cevap = messagebox.askyesno("Çıkış Onayı", mesaj, parent=self.root)
            if not cevap:
                break
            emin_sayisi += 1

    # ==========================================
    # OYUN EKRANI (BOZULMADAN 1.5X ÖLÇEKLENİR)
    # ==========================================
    def oyun_arayuzunu_olustur(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        self.za_warudo_tema_aktif = False
        self.kare_boyutu = self._px(TEMEL_KARE_BOYUTU)
        self.onizleme_kare = self._px(TEMEL_ONIZLEME_KARE)

        self.container.configure(bg='#1e1e1e', padx=self._px(20), pady=self._px(20))

        self.oyun_alani = tk.Frame(self.container, bg='#1e1e1e')
        self.oyun_alani.pack()

        self.board_holder = tk.Frame(
            self.oyun_alani,
            width=GENISLIK * self.kare_boyutu + self._px(16),
            height=YUKSEKLIK * self.kare_boyutu + self._px(16),
            bg='#1e1e1e'
        )
        self.board_holder.grid(row=0, column=0, rowspan=4)
        self.board_holder.pack_propagate(False)

        self.canvas = tk.Canvas(
            self.board_holder,
            width=GENISLIK * self.kare_boyutu,
            height=YUKSEKLIK * self.kare_boyutu,
            bg='#111111',
            highlightthickness=self._px(2),
            highlightbackground='#444444'
        )
        self.canvas.place(x=self._px(6), y=self._px(6))

        self.info_frame = tk.Frame(self.oyun_alani, bg='#1e1e1e', padx=self._px(15))
        self.info_frame.grid(row=0, column=1, sticky="n")

        mod_basliklari = {
            "40_satir": "MOD: 40 SATIR",
            "4_dakika": "MOD: 4 DAKİKA",
            "sinirsiz": "MOD: SINIRSIZ"
        }
        tk.Label(self.info_frame, text=mod_basliklari[self.oyun_modu], font=("Arial", self._px(10), "bold"), fg="#F0A000", bg="#1e1e1e").pack(pady=(0, self._px(3)))
        tk.Label(self.info_frame, text="SONRAKİ (5)", font=("Arial", self._px(9), "bold"), fg="white", bg="#1e1e1e").pack(pady=(0, self._px(2)))

        self.next_canvas = tk.Canvas(
            self.info_frame,
            width=5 * self.onizleme_kare,
            height=15 * self.onizleme_kare,
            bg='#111111',
            highlightthickness=self._px(1),
            highlightbackground='#444444'
        )
        self.next_canvas.pack(pady=(0, self._px(4)))

        self.skor_label = tk.Label(self.info_frame, text="SKOR\n0", font=("Arial", self._px(10), "bold"), fg="#00F0F0", bg="#1e1e1e")
        self.skor_label.pack(pady=self._px(1))

        self.satir_label = tk.Label(self.info_frame, text="SATIR\n0", font=("Arial", self._px(10), "bold"), fg="#00F000", bg="#1e1e1e")
        self.satir_label.pack(pady=self._px(1))

        self.sure_label = tk.Label(self.info_frame, text="SÜRE\n00:00", font=("Arial", self._px(10), "bold"), fg="white", bg="#1e1e1e")
        self.sure_label.pack(pady=self._px(1))

        # SPELL BOOK PANELİ
        spell_kutusu = tk.Frame(
            self.info_frame, bg="#161616",
            highlightthickness=self._px(1), highlightbackground="#F0A000",
            padx=self._px(8), pady=self._px(4)
        )
        spell_kutusu.pack(fill="x", pady=(self._px(4), self._px(3)))

        tk.Label(
            spell_kutusu, text="SPELL BOOK",
            font=("Arial", self._px(9), "bold"), fg="#F0A000", bg="#161616"
        ).pack()

        self.master_spark_label = tk.Label(
            spell_kutusu, text="[Z] Master Spark: HAZIR",
            font=("Arial", self._px(8), "bold"), fg="#00F0F0", bg="#161616"
        )
        self.master_spark_label.pack(anchor="w", pady=(self._px(1), 0))

        self.philosopher_stone_label = tk.Label(
            spell_kutusu, text="[X] Philosopher's Stone: HAZIR",
            font=("Arial", self._px(8), "bold"), fg="#FF66CC", bg="#161616"
        )
        self.philosopher_stone_label.pack(anchor="w", pady=(self._px(1), 0))

        self.sakuya_world_label = tk.Label(
            spell_kutusu, text="[C] Sakuya's World: HAZIR",
            font=("Arial", self._px(8), "bold"), fg="#99CCFF", bg="#161616"
        )
        self.sakuya_world_label.pack(anchor="w", pady=(self._px(1), 0))

        kontroller = "← → : Hareket | ↑ : Döndür | ↓ : İn\nSpace : Düşür | P : Pause\nZ : M.Spark | X : P.Stone | C : Sakuya"
        tk.Label(self.info_frame, text=kontroller, font=("Arial", self._px(8)), fg="#aaaaaa", bg="#1e1e1e", justify="center").pack(pady=(self._px(3), 0))

        self.etiketleri_guncelle()
        self.spell_durumu_guncelle()
        if self.oyun_modu == "4_dakika":
            kalan = 240 - self.gecen_sure_sn
            self.sure_label.config(text=f"KALAN SÜRE\n{self.sure_formatla(kalan)}")
        else:
            self.sure_label.config(text=f"SÜRE\n{self.sure_formatla(self.gecen_sure_sn)}")

        self.sonrakini_ciz()
        self.ciz()

    def oyunu_baslat(self, mod="sinirsiz"):
        self.ekrani_temizle()
        self.ses_yoneticisi.dosyalari_tara()

        if mod == "4_dakika":
            hedef_muzik = self.ses_yoneticisi.bulunan_dosyalar.get("4dk_music")
        else:
            hedef_muzik = self.ses_yoneticisi.bulunan_dosyalar.get("normal_music")

        if hedef_muzik:
            self.ses_yoneticisi.muzik_baslat(hedef_muzik, sifirla=True)
        else:
            self.ses_yoneticisi.muzik_durdur()

        self.aktif_oyun_ekrani = True
        self.mevcut_ekran = "oyun"
        self.oyun_modu = mod

        self.tahta = [[None for _ in range(GENISLIK)] for _ in range(YUKSEKLIK)]
        self.skor = 0
        self.seviye = 1
        self.silinen_satir = 0
        self.hiz = BASLANGIC_HIZI
        self.oyun_bitti = False
        self.oyun_kazanildi = False
        self.duraklatildi = False
        self.pause_ayarlari_acik = False
        self.animasyon_aktif = False
        self.sarsinti_aktif = False
        self.iz_efekti = []
        self.kirilma_parcalari = []
        self.kirilma_catlaklari = []
        self.kirilma_kaynak_hucreler = []

        # Spell 1: Master Spark (Z)
        self.master_spark_hazir_zamani = 0.0
        self.master_spark_lazer_adimi = 0
        self.ms_kullanim_hakki = 1 if mod == "40_satir" else None

        # Spell 2: Philosopher's Stone (X)
        self.philosopher_stone_anim_adimi = 0
        self.ps_kuyruktaki_blok = 0
        self.ps_aktif_blok = False
        self.ps_kullanim_hakki = 1 if mod == "40_satir" else None
        self.ps_kalan_blok = 0

        # Spell 3: Sakuya's World (C)
        self.sakuya_zaman_durdurma_aktif = False
        self.sakuya_zaman_bitis = 0.0
        self.sakuya_zaman_intro_adimi = 0
        self.sakuya_devam_yazi_bitis = 0.0
        self.sakuya_bicak_adimi = 0
        self.sakuya_bicak_y = 0.0
        self.sw_kullanim_hakki = 1 if mod in ("40_satir", "4_dakika") else None
        self.sw_hazir = True
        self.sw_tetris_sayaci = 0

        self.combo_sayaci = 0
        self.son_silme_zamani = 0.0
        self.aktif_combo_yazisi = ""

        self.baslangic_zamani = time.time()
        self.duraklatma_toplam = 0
        self.duraklatma_baslangic = None
        self.gecen_sure_sn = 0

        self.tas_kuyrugu = []
        self.kuyrugu_doldur()

        self.oyun_arayuzunu_olustur()
        self.pencere_boyutunu_guncelle()

        self.root.bind("<Left>", lambda e: self.hareket(-1, 0))
        self.root.bind("<Right>", lambda e: self.hareket(1, 0))
        self.root.bind("<Down>", lambda e: self.hareket(0, 1))
        self.root.bind("<Up>", lambda e: self.dondur())
        self.root.bind("<space>", lambda e: self.sert_dusur())
        self.root.bind("<p>", lambda e: self.duraklat())
        self.root.bind("<P>", lambda e: self.duraklat())
        self.root.bind("<z>", lambda e: self.master_spark_kullan())
        self.root.bind("<Z>", lambda e: self.master_spark_kullan())
        self.root.bind("<x>", lambda e: self.philosopher_stone_kullan())
        self.root.bind("<X>", lambda e: self.philosopher_stone_kullan())
        self.root.bind("<c>", lambda e: self.sakuya_world_kullan())
        self.root.bind("<C>", lambda e: self.sakuya_world_kullan())

        self.yeni_tas()
        self.etiketleri_guncelle()
        self.ciz()
        self.dongu()
        self.sure_guncelle()

    # ==========================================
    # 4 DAKİKA MODU MÜZİK HIZ & TON KONTROLÜ
    # ==========================================
    def _4dk_muzik_durumu_guncelle(self):
        if self.oyun_modu != "4_dakika" or not self.aktif_oyun_ekrani or self.oyun_bitti:
            return

        kalan = max(0.0, 240.0 - self.gecen_sure_sn)

        if kalan <= 15.0:
            hedef_hiz = 1.5
        elif kalan <= 60.0:
            hedef_hiz = 1.25
        else:
            hedef_hiz = 1.0

        tehlike_var_mi = any(
            self.tahta[r][x] is not None
            for r in range(5)
            for x in range(GENISLIK)
        )
        hedef_pitch = TEHLIKE_PITCH_CARPANI if tehlike_var_mi else 1.0

        self.ses_yoneticisi.muzik_efekt_ayarla(hedef_hiz, hedef_pitch)

    # ==========================================
    # SPELLER: DURUM & HIZ HESAPLAMA
    # ==========================================
    def _philosopher_stone_aktif_mi(self):
        return self.ps_kuyruktaki_blok > 0 or self.ps_aktif_blok

    def _efektif_hiz_ms(self):
        if self._philosopher_stone_aktif_mi():
            return int(round(self.hiz / PHILOSOPHER_STONE_HIZ_CARPANI))
        return self.hiz

    def spell_durumu_guncelle(self):
        if not self.aktif_oyun_ekrani:
            return
        simdi = time.time()

        # [Z] Master Spark
        if hasattr(self, "master_spark_label"):
            if self.oyun_modu == "40_satir":
                if self.ms_kullanim_hakki and self.ms_kullanim_hakki > 0:
                    self.master_spark_label.config(text="[Z] Master Spark: HAZIR", fg="#00F0F0")
                else:
                    self.master_spark_label.config(text="[Z] Master Spark: KULLANILDI", fg="#666666")
            else:
                kalan_ms = self.master_spark_hazir_zamani - simdi
                if kalan_ms <= 0:
                    self.master_spark_label.config(text="[Z] Master Spark: HAZIR", fg="#00F0F0")
                else:
                    self.master_spark_label.config(text=f"[Z] Master Spark: {math.ceil(kalan_ms)}s", fg="#888888")

        # [X] Philosopher's Stone
        if hasattr(self, "philosopher_stone_label"):
            if self._philosopher_stone_aktif_mi():
                kalan_adet = self.ps_kuyruktaki_blok + (1 if self.ps_aktif_blok else 0)
                self.philosopher_stone_label.config(
                    text=f"[X] P. Stone: 0.8x ({kalan_adet} blok)",
                    fg="#F0F000"
                )
            elif self.oyun_modu == "40_satir":
                if self.ps_kullanim_hakki and self.ps_kullanim_hakki > 0:
                    self.philosopher_stone_label.config(text="[X] Philosopher's Stone: HAZIR", fg="#FF66CC")
                else:
                    self.philosopher_stone_label.config(text="[X] Philosopher's Stone: KULLANILDI", fg="#666666")
            else:
                if self.ps_kalan_blok <= 0:
                    self.philosopher_stone_label.config(text="[X] Philosopher's Stone: HAZIR", fg="#FF66CC")
                else:
                    self.philosopher_stone_label.config(text=f"[X] Philosopher's Stone: {self.ps_kalan_blok} blok", fg="#888888")

        # [C] Sakuya's World
        if hasattr(self, "sakuya_world_label"):
            if self.sakuya_zaman_durdurma_aktif:
                kalan_durma = max(0.0, self.sakuya_zaman_bitis - simdi)
                self.sakuya_world_label.config(
                    text=f"[C] Sakuya's World: DURDU ({math.ceil(kalan_durma)}s)",
                    fg="#F0F000"
                )
            elif self.oyun_modu in ("40_satir", "4_dakika"):
                if self.sw_kullanim_hakki and self.sw_kullanim_hakki > 0:
                    self.sakuya_world_label.config(text="[C] Sakuya's World: HAZIR", fg="#99CCFF")
                else:
                    self.sakuya_world_label.config(text="[C] Sakuya's World: KULLANILDI", fg="#666666")
            else:
                if self.sw_hazir:
                    self.sakuya_world_label.config(text="[C] Sakuya's World: HAZIR", fg="#99CCFF")
                else:
                    self.sakuya_world_label.config(
                        text=f"[C] Sakuya's World: {self.sw_tetris_sayaci}/{SAKUYA_TETRIS_HEDEF_SINIRSIZ} Tetris",
                        fg="#888888"
                    )

    # ==========================================
    # SPELL 1: Z TUŞU -> MASTER SPARK
    # ==========================================
    def master_spark_kullan(self):
        if not self.aktif_oyun_ekrani or self.oyun_bitti or self.duraklatildi or self.animasyon_aktif:
            return

        simdi = time.time()
        if self.oyun_modu == "40_satir":
            if not self.ms_kullanim_hakki or self.ms_kullanim_hakki <= 0:
                return
            self.ms_kullanim_hakki = 0
        else:
            if simdi < self.master_spark_hazir_zamani:
                return
            cd = MASTER_SPARK_CD_4DK if self.oyun_modu == "4_dakika" else MASTER_SPARK_CD_SINIRSIZ
            self.master_spark_hazir_zamani = simdi + cd

        self.spell_durumu_guncelle()

        if self.ses_acik.get():
            if self.ses_yoneticisi.bulunan_dosyalar.get("master_spark"):
                self.ses_yoneticisi.master_spark_oynat()
            elif self.ses_yoneticisi.bulunan_dosyalar.get("tetris"):
                self.ses_yoneticisi.tetris_oynat()
            else:
                self.ses_yoneticisi.oynat(7)

        self.sarsinti_aktif = True
        self.ekran_salla(1)

        self.animasyon_aktif = True
        self.master_spark_animasyonu(adim=1)

    def master_spark_animasyonu(self, adim):
        if not self.aktif_oyun_ekrani:
            return

        toplam_adim = 12
        if adim <= toplam_adim:
            self.master_spark_lazer_adimi = adim
            self.ciz()
            self.root.after(45, lambda: self.master_spark_animasyonu(adim + 1))
        else:
            self.master_spark_lazer_adimi = 0

            alt_4_satir = self.tahta[YUKSEKLIK - 4:]
            dolu_olan_satir_sayisi = sum(1 for satir in alt_4_satir if any(hucre is not None for hucre in satir))

            yeni_tahta = [[None for _ in range(GENISLIK)] for _ in range(4)] + self.tahta[:YUKSEKLIK - 4]
            self.tahta = yeni_tahta

            if dolu_olan_satir_sayisi > 0:
                self.silinen_satir += dolu_olan_satir_sayisi
                puanlar = {1: 100, 2: 300, 3: 500, 4: 800}
                self.skor += puanlar.get(dolu_olan_satir_sayisi, 100) * self.seviye
                self.seviye = (self.silinen_satir // 10) + 1
                self.hiz = max(100, BASLANGIC_HIZI - (self.seviye - 1) * 40)
                self.etiketleri_guncelle()

            self.animasyon_aktif = False
            self._4dk_muzik_durumu_guncelle()

            if self.oyun_modu == "40_satir" and self.silinen_satir >= 40:
                self.ciz()
                self.oyunu_bitir(kazandi=True, sebep="40 SATIR TAMAMLANDI!")
                return

            self.ciz()

    # ==========================================
    # SPELL 2: X TUŞU -> PHILOSOPHER'S STONE
    # ==========================================
    def philosopher_stone_kullan(self):
        if not self.aktif_oyun_ekrani or self.oyun_bitti or self.duraklatildi or self.animasyon_aktif:
            return

        if self._philosopher_stone_aktif_mi():
            return

        if self.oyun_modu == "40_satir":
            if not self.ps_kullanim_hakki or self.ps_kullanim_hakki <= 0:
                return
            self.ps_kullanim_hakki = 0
        else:
            if self.ps_kalan_blok > 0:
                return
            self.ps_kalan_blok = (
                PHILOSOPHER_STONE_BLOK_4DK
                if self.oyun_modu == "4_dakika"
                else PHILOSOPHER_STONE_BLOK_SINIRSIZ
            )

        while len(self.tas_kuyrugu) < 10:
            torba = list(TEMEL_SEKILLER.keys())
            random.shuffle(torba)
            self.tas_kuyrugu.extend(torba)

        donusen_bloklar = ['I'] * 4 + ['O'] * 4 + ['.'] * 4
        self.tas_kuyrugu = donusen_bloklar + self.tas_kuyrugu[8:]

        self.ps_kuyruktaki_blok = 12
        self.ps_aktif_blok = False

        self.sonrakini_ciz()
        self.spell_durumu_guncelle()

        if self.dongu_id:
            self.root.after_cancel(self.dongu_id)
            self.dongu_id = self.root.after(self._efektif_hiz_ms(), self.dongu)

        if self.ses_acik.get():
            if self.ses_yoneticisi.bulunan_dosyalar.get("philosopher_stone"):
                self.ses_yoneticisi.philosopher_stone_oynat()
            else:
                self.ses_yoneticisi.oynat(5)

        self.animasyon_aktif = True
        self.philosopher_stone_animasyonu(adim=1)

    def philosopher_stone_animasyonu(self, adim):
        if not self.aktif_oyun_ekrani:
            return

        toplam_adim = 14
        if adim <= toplam_adim:
            self.philosopher_stone_anim_adimi = adim
            self.ciz()
            self.root.after(50, lambda: self.philosopher_stone_animasyonu(adim + 1))
        else:
            self.philosopher_stone_anim_adimi = 0
            self.animasyon_aktif = False
            self.ciz()

    # ==========================================
    # SPELL 3: C TUŞU -> SAKUYA'S WORLD (ZA WARUDO)
    # ==========================================
    def sakuya_world_kullan(self):
        if (
            not self.aktif_oyun_ekrani
            or self.oyun_bitti
            or self.duraklatildi
            or self.animasyon_aktif
            or self.sakuya_zaman_durdurma_aktif
        ):
            return

        if self.oyun_modu in ("40_satir", "4_dakika"):
            if not self.sw_kullanim_hakki or self.sw_kullanim_hakki <= 0:
                return
            self.sw_kullanim_hakki = 0
        else:
            if not self.sw_hazir:
                return
            self.sw_hazir = False
            self.sw_tetris_sayaci = 0

        simdi = time.time()
        self.sakuya_zaman_durdurma_aktif = True
        self.sakuya_zaman_bitis = simdi + SAKUYA_TIME_STOP_SURE
        self.spell_durumu_guncelle()

        if self.ses_acik.get():
            if self.ses_yoneticisi.bulunan_dosyalar.get("sakuya_stop"):
                self.ses_yoneticisi.sakuya_stop_oynat()
            else:
                self.ses_yoneticisi.oynat(6)

        self.animasyon_aktif = True
        self.sakuya_zaman_intro_animasyonu(adim=1)

    def sakuya_zaman_intro_animasyonu(self, adim):
        if not self.aktif_oyun_ekrani:
            return

        toplam_adim = 14
        if adim <= toplam_adim:
            self.sakuya_zaman_intro_adimi = adim
            self.ciz()
            self.root.after(45, lambda: self.sakuya_zaman_intro_animasyonu(adim + 1))
        else:
            self.sakuya_zaman_intro_adimi = 0
            self.animasyon_aktif = False
            self.ciz()

    def _sakuya_zaman_sona_erdi_baslat(self):
        self.sakuya_zaman_durdurma_aktif = False
        self.sakuya_zaman_intro_adimi = 0
        self.sakuya_devam_yazi_bitis = time.time() + 1.5
        self.spell_durumu_guncelle()

        if self.ses_acik.get():
            if self.ses_yoneticisi.bulunan_dosyalar.get("sakuya_knife"):
                self.ses_yoneticisi.sakuya_knife_oynat()
            elif self.ses_yoneticisi.bulunan_dosyalar.get("tetris"):
                self.ses_yoneticisi.tetris_oynat()
            else:
                self.ses_yoneticisi.oynat(7)

        self.animasyon_aktif = True
        self.sakuya_bicak_animasyonu(adim=1)

    def sakuya_bicak_animasyonu(self, adim):
        if not self.aktif_oyun_ekrani:
            return

        toplam_adim = 18
        if adim <= toplam_adim:
            self.sakuya_bicak_adimi = adim
            if adim >= 6:
                ilerleme = (adim - 5) / 13.0
                self.sakuya_bicak_y = ilerleme * (YUKSEKLIK + 1)

                kesilen_son_satir = min(YUKSEKLIK - 1, int(self.sakuya_bicak_y))
                silinen_hucre = 0
                for r in range(max(0, kesilen_son_satir + 1)):
                    for col in (3, 4, 5, 6):
                        if self.tahta[r][col] is not None:
                            self.tahta[r][col] = None
                            silinen_hucre += 1
                if silinen_hucre > 0:
                    self.skor += silinen_hucre * 15
                    self.etiketleri_guncelle()

                if adim == 17:
                    self.sarsinti_aktif = True
                    self.ekran_salla(1)

            self.ciz()
            self.root.after(42, lambda: self.sakuya_bicak_animasyonu(adim + 1))
        else:
            for r in range(YUKSEKLIK):
                for col in (3, 4, 5, 6):
                    self.tahta[r][col] = None

            self.sakuya_bicak_adimi = 0
            self.sakuya_bicak_y = 0.0
            self.animasyon_aktif = False
            self._4dk_muzik_durumu_guncelle()
            self.ciz()

    def kuyrugu_doldur(self):
        while len(self.tas_kuyrugu) < 6:
            torba = list(TEMEL_SEKILLER.keys())
            random.shuffle(torba)
            self.tas_kuyrugu.extend(torba)

    def sure_formatla(self, saniye):
        saniye = max(0, int(saniye))
        dk = saniye // 60
        sn = saniye % 60
        return f"{dk:02d}:{sn:02d}"

    def sure_guncelle(self):
        if not self.aktif_oyun_ekrani or self.oyun_bitti:
            return

        if not self.duraklatildi:
            simdi = time.time()
            self.gecen_sure_sn = simdi - self.baslangic_zamani - self.duraklatma_toplam

            if self.sakuya_zaman_durdurma_aktif and simdi >= self.sakuya_zaman_bitis:
                self._sakuya_zaman_sona_erdi_baslat()

            self.spell_durumu_guncelle()
            self._4dk_muzik_durumu_guncelle()

            if (self.sakuya_zaman_durdurma_aktif or simdi < self.sakuya_devam_yazi_bitis) and not self.animasyon_aktif:
                self.ciz()

            if self.oyun_modu == "4_dakika":
                kalan = 240 - self.gecen_sure_sn
                self.sure_label.config(text=f"KALAN SÜRE\n{self.sure_formatla(kalan)}")
                if kalan <= 0:
                    self.oyunu_bitir(kazandi=True, sebep="SÜRE DOLDU!")
                    return
            else:
                self.sure_label.config(text=f"SÜRE\n{self.sure_formatla(self.gecen_sure_sn)}")

        self.zamanlayici_id = self.root.after(100, self.sure_guncelle)

    def ekran_salla(self, yon=1, adim=0, eksen="x", ofset_listesi=None):
        """Tahta tuvalini yatay veya dikey yönde kısa süreli sarsar."""
        if not self.aktif_oyun_ekrani:
            return
        if adim == 0 and self.sarsinti_id:
            self.root.after_cancel(self.sarsinti_id)
            self.sarsinti_id = None

        if ofset_listesi is None:
            if eksen == "y":
                ofset_listesi = [self._px(3) * yon, -self._px(2) * yon, self._px(1) * yon, 0]
            else:
                ofset_listesi = [self._px(4) * yon, -self._px(3) * yon, self._px(2) * yon, 0]

        base_x = self._px(6)
        base_y = self._px(6)
        if adim < len(ofset_listesi):
            dx = ofset_listesi[adim] if eksen == "x" else 0
            dy = ofset_listesi[adim] if eksen == "y" else 0
            self.canvas.place(x=base_x + dx, y=base_y + dy)
            self.sarsinti_id = self.root.after(
                28,
                lambda: self.ekran_salla(yon, adim + 1, eksen=eksen, ofset_listesi=ofset_listesi)
            )
        else:
            self.canvas.place(x=base_x, y=base_y)
            self.sarsinti_aktif = False
            self.sarsinti_id = None

    def _kirilma_hazirla(self, dolu_satirlar):
        """4 satırlık Tetris temizlemesi öncesi hücre renklerini ve çatlak çizgilerini hazırlar."""
        self.kirilma_kaynak_hucreler = [
            (x, y, self.tahta[y][x])
            for y in dolu_satirlar
            for x in range(GENISLIK)
            if self.tahta[y][x] is not None
        ]
        self.kirilma_catlaklari = []
        for satir_y in dolu_satirlar:
            nokta_sayisi = 6
            px = 0.0
            py = satir_y + random.uniform(0.25, 0.75)
            for adim in range(1, nokta_sayisi + 1):
                nx = (GENISLIK * adim) / nokta_sayisi
                ny = satir_y + random.uniform(0.12, 0.88)
                self.kirilma_catlaklari.append((px, py, nx, ny))
                # Dikey/çapraz küçük kırık dallar
                if adim < nokta_sayisi:
                    dal_x = nx + random.uniform(-0.35, 0.35)
                    dal_y = satir_y + (0.05 if ny > satir_y + 0.5 else 0.95)
                    self.kirilma_catlaklari.append((nx, ny, dal_x, dal_y))
                px, py = nx, ny

    def _kirilma_patlat(self):
        """4 satır patladığında blokları çevreye saçılan kırık parçalara dönüştürür."""
        if not self.kirilma_kaynak_hucreler:
            return
        if self.kirilma_anim_id:
            self.root.after_cancel(self.kirilma_anim_id)
            self.kirilma_anim_id = None

        parcalar = []
        merkez_x = GENISLIK / 2.0
        for cx, cy, renk in self.kirilma_kaynak_hucreler:
            yon_x = (cx + 0.5 - merkez_x) / merkez_x
            for _ in range(3):
                parcalar.append({
                    "x": cx + random.uniform(0.15, 0.85),
                    "y": cy + random.uniform(0.15, 0.85),
                    "vx": yon_x * random.uniform(0.10, 0.28) + random.uniform(-0.14, 0.14),
                    "vy": random.uniform(-0.36, -0.06),
                    "boyut": random.uniform(0.18, 0.34),
                    "aci": random.uniform(0, math.tau),
                    "d_aci": random.uniform(-0.38, 0.38),
                    "renk": "#FFFFFF" if random.random() < 0.22 else renk,
                    "yasam": 0,
                    "max_yasam": random.randint(12, 17),
                })

        self.kirilma_kaynak_hucreler = []
        self.kirilma_catlaklari = []
        self.kirilma_parcalari = parcalar
        self._kirilma_animasyonu_adim()

    def _kirilma_animasyonu_adim(self):
        """Kırılan blok parçacıklarının uçuş ve düşüş fiziğini günceller."""
        if not self.aktif_oyun_ekrani:
            self.kirilma_parcalari = []
            self.kirilma_anim_id = None
            return

        if not self.duraklatildi:
            kalan = []
            for p in self.kirilma_parcalari:
                p["yasam"] += 1
                if p["yasam"] >= p["max_yasam"]:
                    continue
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vy"] += 0.045
                p["vx"] *= 0.96
                p["aci"] += p["d_aci"]
                if -1.5 <= p["x"] <= GENISLIK + 1.5 and p["y"] <= YUKSEKLIK + 1.5:
                    kalan.append(p)
            self.kirilma_parcalari = kalan

        self.ciz()
        if self.kirilma_parcalari:
            self.kirilma_anim_id = self.root.after(28, self._kirilma_animasyonu_adim)
        else:
            self.kirilma_anim_id = None

    def yeni_tas(self):
        self.kuyrugu_doldur()
        self.aktif_ad = self.tas_kuyrugu.pop(0)
        self.kuyrugu_doldur()

        if self.ps_kuyruktaki_blok > 0:
            self.ps_kuyruktaki_blok -= 1
            self.ps_aktif_blok = True
        else:
            self.ps_aktif_blok = False
        self.spell_durumu_guncelle()

        sekil, renk = SEKILLER[self.aktif_ad]
        self.aktif_sekil = [satir[:] for satir in sekil]
        self.aktif_renk = renk
        self.tas_x = GENISLIK // 2 - len(self.aktif_sekil[0]) // 2
        self.tas_y = 0

        self.sonrakini_ciz()

        if self.carpisma_var_mi(self.aktif_sekil, self.tas_x, self.tas_y):
            self.oyunu_bitir(kazandi=False, sebep="OYUN BİTTİ")

    def carpisma_var_mi(self, sekil, ofset_x, ofset_y):
        for y, satir in enumerate(sekil):
            for x, hucre in enumerate(satir):
                if hucre:
                    yeni_x = x + ofset_x
                    yeni_y = y + ofset_y
                    if yeni_x < 0 or yeni_x >= GENISLIK or yeni_y >= YUKSEKLIK:
                        return True
                    if yeni_y >= 0 and self.tahta[yeni_y][yeni_x] is not None:
                        return True
        return False

    def hayalet_y_hesapla(self):
        hayalet_y = self.tas_y
        while not self.carpisma_var_mi(self.aktif_sekil, self.tas_x, hayalet_y + 1):
            hayalet_y += 1
        return hayalet_y

    def hareket(self, dx, dy):
        if self.oyun_bitti or self.duraklatildi or self.animasyon_aktif:
            return False
        if not self.carpisma_var_mi(self.aktif_sekil, self.tas_x + dx, self.tas_y + dy):
            self.tas_x += dx
            self.tas_y += dy
            self.ciz()
            return True
        elif dy == 1:
            self.tasi_sabitle()
        elif dx != 0 and not self.sarsinti_aktif:
            self.sarsinti_aktif = True
            self.ekran_salla(dx)
        return False

    def sert_dusur(self):
        if self.oyun_bitti or self.duraklatildi or self.animasyon_aktif:
            return
        baslangic_y = self.tas_y
        hedef_y = self.hayalet_y_hesapla()

        if hedef_y > baslangic_y:
            self.iz_efekti = []
            for y, satir in enumerate(self.aktif_sekil):
                for x, hucre in enumerate(satir):
                    if hucre:
                        self.iz_efekti.append((self.tas_x + x, baslangic_y + y, hedef_y + y, self.aktif_renk))
            self.root.after(120, self.izi_temizle)

        self.skor += (hedef_y - baslangic_y) * 2
        self.tas_y = hedef_y
        self.etiketleri_guncelle()
        self.tasi_sabitle()

    def izi_temizle(self):
        if self.aktif_oyun_ekrani:
            self.iz_efekti = []
            self.ciz()

    def dondur(self):
        if self.oyun_bitti or self.duraklatildi or self.animasyon_aktif:
            return

        dondurulmus = [list(satir) for satir in zip(*self.aktif_sekil[::-1])]

        for kaydirma in (0, -1, 1, -2, 2):
            if not self.carpisma_var_mi(dondurulmus, self.tas_x + kaydirma, self.tas_y):
                self.tas_x += kaydirma
                self.aktif_sekil = dondurulmus
                self.ciz()
                return

    def tasi_sabitle(self):
        for y, satir in enumerate(self.aktif_sekil):
            for x, hucre in enumerate(satir):
                if hucre and self.tas_y + y >= 0:
                    self.tahta[self.tas_y + y][self.tas_x + x] = self.aktif_renk

        if self.ps_kalan_blok > 0:
            self.ps_kalan_blok -= 1
            self.spell_durumu_guncelle()

        self._4dk_muzik_durumu_guncelle()

        dolu_satirlar = [i for i, satir in enumerate(self.tahta) if all(hucre is not None for hucre in satir)]
        if not dolu_satirlar and self.ses_acik.get():
            self.ses_yoneticisi.dusme_oynat()

        self.satirlari_kontrol_et(dolu_satirlar)

    def satirlari_kontrol_et(self, dolu_satirlar=None):
        if dolu_satirlar is None:
            dolu_satirlar = [i for i, satir in enumerate(self.tahta) if all(hucre is not None for hucre in satir)]

        if dolu_satirlar:
            if len(dolu_satirlar) == 4 and self.oyun_modu == "sinirsiz" and not self.sw_hazir:
                self.sw_tetris_sayaci += 1
                if self.sw_tetris_sayaci >= SAKUYA_TETRIS_HEDEF_SINIRSIZ:
                    self.sw_hazir = True
                    self.sw_tetris_sayaci = 0
                self.spell_durumu_guncelle()

            simdi = time.time()
            if self.son_silme_zamani > 0 and (simdi - self.son_silme_zamani) <= 2.0:
                self.combo_sayaci += 1
            else:
                self.combo_sayaci = 1
            self.son_silme_zamani = simdi

            if self.combo_sayaci >= 2:
                self.aktif_combo_yazisi = f"COMBO X{self.combo_sayaci}"
                if self.combo_temizle_id:
                    self.root.after_cancel(self.combo_temizle_id)
                self.combo_temizle_id = self.root.after(1500, self.combo_yazisini_gizle)
            else:
                self.aktif_combo_yazisi = ""

            if self.ses_acik.get():
                if len(dolu_satirlar) == 4:
                    self.ses_yoneticisi.tetris_oynat()
                else:
                    self.ses_yoneticisi.oynat(self.combo_sayaci)

            if len(dolu_satirlar) == 4:
                self._kirilma_hazirla(dolu_satirlar)
            else:
                self.kirilma_catlaklari = []
                self.kirilma_kaynak_hucreler = []

            self.animasyon_aktif = True
            self.satir_parlama_animasyonu(dolu_satirlar, adim=0)
        else:
            self.yeni_tas()
            self.ciz()

    def combo_yazisini_gizle(self):
        self.aktif_combo_yazisi = ""
        if self.aktif_oyun_ekrani:
            self.ciz()

    def satir_parlama_animasyonu(self, dolu_satirlar, adim):
        if not self.aktif_oyun_ekrani:
            return
        if adim < 4:
            renk = "#FFFFFF" if adim % 2 == 0 else ("#00F0F0" if len(dolu_satirlar) == 4 else "#333333")
            for satir_idx in dolu_satirlar:
                for x in range(GENISLIK):
                    self.tahta[satir_idx][x] = renk
            self.ciz()
            self.root.after(60, lambda: self.satir_parlama_animasyonu(dolu_satirlar, adim + 1))
        else:
            yeni_tahta = [satir for i, satir in enumerate(self.tahta) if i not in dolu_satirlar]
            temizlenen = len(dolu_satirlar)
            for _ in range(temizlenen):
                yeni_tahta.insert(0, [None for _ in range(GENISLIK)])

            self.tahta = yeni_tahta
            self.silinen_satir += temizlenen
            puanlar = {1: 100, 2: 300, 3: 500, 4: 800}
            self.skor += puanlar.get(temizlenen, 100) * self.seviye
            self.seviye = (self.silinen_satir // 10) + 1
            self.hiz = max(100, BASLANGIC_HIZI - (self.seviye - 1) * 40)

            self.son_silme_zamani = time.time()

            self.etiketleri_guncelle()
            self.animasyon_aktif = False
            self._4dk_muzik_durumu_guncelle()

            self.sarsinti_aktif = True
            if temizlenen == 4:
                self.ekran_salla(1, eksen="y", ofset_listesi=[self._px(4), -self._px(3), self._px(2), -self._px(1), 0])
                self._kirilma_patlat()
            else:
                self.ekran_salla(1, eksen="y")

            if self.oyun_modu == "40_satir" and self.silinen_satir >= 40:
                self.ciz()
                self.oyunu_bitir(kazandi=True, sebep="40 SATIR TAMAMLANDI!")
                return

            self.yeni_tas()
            self.ciz()

    def oyunu_bitir(self, kazandi=False, sebep="OYUN BİTTİ"):
        self.oyun_bitti = True
        self.oyun_kazanildi = kazandi
        self.bitis_sebebi = sebep

        # Oyun içi müziği durdur ve skor/isim girişi için bitiş müziğini başlat
        self.ses_yoneticisi.muzik_durdur()
        self.ses_yoneticisi.dosyalari_tara()
        gameover_yol = self.ses_yoneticisi.bulunan_dosyalar.get("gameover_music")
        if gameover_yol:
            self.ses_yoneticisi.muzik_baslat(gameover_yol, sifirla=True)

        self.ciz()
        self.isim_giris_penceresi_ac()

    def isim_giris_penceresi_ac(self):
        modal = tk.Toplevel(self.root)
        modal.title("Skor Kaydet")
        modal.resizable(False, False)
        modal.configure(bg="#1e1e1e", padx=25, pady=20)
        modal.transient(self.root)
        modal.grab_set()

        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() // 2) - 130
        y = self.root.winfo_rooty() + (self.root.winfo_height() // 2) - 100
        modal.geometry(f"+{x}+{y}")
        modal.lift()
        modal.focus_force()

        renk = "#00F000" if self.oyun_kazanildi else "#F00000"
        tk.Label(modal, text=self.bitis_sebebi, font=("Arial", 14, "bold"), fg=renk, bg="#1e1e1e").pack(pady=(0, 8))
        tk.Label(
            modal,
            text=f"Skor: {self.skor} | Satır: {self.silinen_satir}",
            font=("Arial", 10), fg="white", bg="#1e1e1e"
        ).pack(pady=(0, 12))

        tk.Label(modal, text="3 HARFLİ İSMİNİ GİR:", font=("Arial", 10, "bold"), fg="#00F0F0", bg="#1e1e1e").pack()

        isim_var = tk.StringVar()

        def karakter_sinirla(*args):
            deger = isim_var.get().upper()
            temiz = "".join(c for c in deger if c.isalnum())[:3]
            if isim_var.get() != temiz:
                isim_var.set(temiz)

        isim_var.trace_add("write", karakter_sinirla)

        entry = tk.Entry(
            modal, textvariable=isim_var, font=("Courier", 20, "bold"),
            width=5, justify="center", bg="#111111", fg="#F0F000", insertbackground="white"
        )
        entry.pack(pady=10)
        entry.focus_set()

        def kaydet_ve_kapat(event=None):
            girilen = isim_var.get().strip()
            if len(girilen) < 3:
                girilen = girilen.ljust(3, "_")
            sure_str = self.sure_formatla(self.gecen_sure_sn)
            self.skor_kaydet(girilen, self.oyun_modu, self.skor, self.silinen_satir, sure_str)
            modal.destroy()
            self.skor_tablosu_menusu(filtre_mod=self.oyun_modu)

        modal.protocol("WM_DELETE_WINDOW", kaydet_ve_kapat)
        entry.bind("<Return>", kaydet_ve_kapat)

        tk.Button(
            modal, text="KAYDET", command=kaydet_ve_kapat,
            font=("Arial", 11, "bold"), bg="#00F0F0", fg="#111111",
            width=12, pady=5, bd=0, cursor="hand2"
        ).pack(pady=(5, 0))

    # ==========================================
    # PAUSE (DURAKLATMA) MENÜSÜ
    # ==========================================
    def pause_menusu_goster(self):
        self.pause_menusu_gizle()
        self.pause_overlay = tk.Frame(
            self.board_holder, bg="#161616",
            highlightthickness=self._px(2), highlightbackground="#00F0F0",
            padx=self._px(20), pady=self._px(20)
        )
        self.pause_overlay.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            self.pause_overlay, text="DURAKLATILDI",
            font=("Arial", self._px(16), "bold"), fg="#00F0F0", bg="#161616"
        ).pack(pady=(0, self._px(15)))

        btn_stil = {
            "font": ("Arial", self._px(11), "bold"),
            "width": 16,
            "pady": self._px(7),
            "bg": "#2d2d2d",
            "fg": "white",
            "activebackground": "#444444",
            "activeforeground": "#00F0F0",
            "bd": 0,
            "cursor": "hand2"
        }

        tk.Button(self.pause_overlay, text="DEVAM", command=self.duraklat, **btn_stil).pack(pady=self._px(5))
        tk.Button(self.pause_overlay, text="AYARLAR", command=self.pause_ayarlar_ac, **btn_stil).pack(pady=self._px(5))
        tk.Button(
            self.pause_overlay, text="ANA MENÜYE DÖN", command=self.ana_menuyu_goster,
            font=("Arial", self._px(11), "bold"), width=16, pady=self._px(7),
            bg="#4a1c1c", fg="#ff6b6b", activebackground="#6e2626",
            activeforeground="white", bd=0, cursor="hand2"
        ).pack(pady=(self._px(5), 0))

    def pause_menusu_gizle(self):
        if self.pause_overlay:
            self.pause_overlay.destroy()
            self.pause_overlay = None

    def pause_ayarlar_ac(self):
        self.pause_ayarlari_acik = True

        def ayarlardan_don():
            self.pause_ayarlari_acik = False

        self.ayarlar_menusu(oyundan_geldi=True, donus_callback=ayarlardan_don)

    def duraklat(self):
        if self.oyun_bitti or self.animasyon_aktif or self.pause_ayarlari_acik:
            return

        self.duraklatildi = not self.duraklatildi
        if self.duraklatildi:
            self.duraklatma_baslangic = time.time()
            self.ciz()
            self.pause_menusu_goster()
        else:
            self.pause_menusu_gizle()
            if self.duraklatma_baslangic:
                gecen_duraklama = time.time() - self.duraklatma_baslangic
                self.duraklatma_toplam += gecen_duraklama
                if self.son_silme_zamani > 0:
                    self.son_silme_zamani += gecen_duraklama
                if self.master_spark_hazir_zamani > self.duraklatma_baslangic:
                    self.master_spark_hazir_zamani += gecen_duraklama
                if self.sakuya_zaman_durdurma_aktif:
                    self.sakuya_zaman_bitis += gecen_duraklama
                if self.sakuya_devam_yazi_bitis > self.duraklatma_baslangic:
                    self.sakuya_devam_yazi_bitis += gecen_duraklama
            self.ciz()

    def etiketleri_guncelle(self):
        self.skor_label.config(text=f"SKOR\n{self.skor}")
        if self.oyun_modu == "40_satir":
            self.satir_label.config(text=f"SATIR\n{self.silinen_satir} / 40")
        else:
            self.satir_label.config(text=f"SATIR\n{self.silinen_satir}")

    def kare_ciz(self, canvas, x, y, renk, sadece_cerceve=False, boyut=None, negatif=False):
        if boyut is None:
            boyut = self.kare_boyutu
        x1 = x * boyut
        y1 = y * boyut
        x2 = x1 + boyut
        y2 = y1 + boyut
        cizim_renk = self._renk_tersle(renk) if negatif else renk
        if sadece_cerceve:
            p2 = self._px(2)
            p3 = self._px(3)
            canvas.create_rectangle(x1 + p2, y1 + p2, x2 - p2, y2 - p2, outline=cizim_renk, width=p2, dash=(p3, p3))
        else:
            p1 = self._px(1)
            kenar_renk = self._renk_tersle('#222222') if negatif else '#222222'
            canvas.create_rectangle(x1 + p1, y1 + p1, x2 - p1, y2 - p1, fill=cizim_renk, outline=kenar_renk)

    def sonrakini_ciz(self, negatif=False):
        self.next_canvas.delete("all")
        p6 = self._px(6)
        ayrac_renk = self._renk_tersle('#222222') if negatif else '#222222'
        for index, sekil_adi in enumerate(self.tas_kuyrugu[:5]):
            sekil, renk = SEKILLER[sekil_adi]
            ofset_x = (5 - len(sekil[0])) / 2
            ofset_y = index * 3 + (3 - len(sekil)) / 2

            if index > 0:
                cizgi_y = index * 3 * self.onizleme_kare
                self.next_canvas.create_line(p6, cizgi_y, 5 * self.onizleme_kare - p6, cizgi_y, fill=ayrac_renk)

            for y, satir in enumerate(sekil):
                for x, hucre in enumerate(satir):
                    if hucre:
                        self.kare_ciz(
                            self.next_canvas,
                            x + ofset_x,
                            y + ofset_y,
                            renk,
                            boyut=self.onizleme_kare,
                            negatif=negatif
                        )

    def _master_spark_animasyonu_ciz(self, kb):
        adim = getattr(self, "master_spark_lazer_adimi", 0)
        if adim <= 0:
            return

        y_ust = (YUKSEKLIK - 4) * kb
        y_alt = YUKSEKLIK * kb
        y_orta = (y_ust + y_alt) // 2
        tahta_w = GENISLIK * kb

        if adim <= 10:
            zemin_renk = "#2a0038" if adim % 2 == 1 else "#002b38"
            self.canvas.create_rectangle(0, y_ust, tahta_w, y_alt, fill=zemin_renk, outline="")

        sprite_bilgi = self._master_spark_sprite_hazirla(int(round(4.1 * kb)))

        if sprite_bilgi:
            photo, sw, sh = sprite_bilgi
            self.ms_aktif_photo = photo

            hedef_cx = int(sw * 0.52) + self._px(4)
            if adim <= 3:
                ilerleme = adim / 3.0
                cx = int((-sw * 0.4) + (hedef_cx + sw * 0.4) * ilerleme)
                cy = y_orta + int(math.sin(adim * 1.4) * self._px(4))
            elif adim <= 10:
                tepme = -self._px(3) if adim % 2 == 0 else self._px(1)
                titreme_y = int(math.sin(adim * 2.1) * self._px(3))
                cx = hedef_cx + tepme
                cy = y_orta + titreme_y
            else:
                cikis = (adim - 10) / 2.0
                cx = int(hedef_cx - cikis * (sw * 0.9))
                cy = y_orta - int(cikis * self._px(8))

            el_x = max(self._px(8), cx + int(sw * 0.36))
            el_y = cy + int(sh * 0.06)
        else:
            cx = int(1.6 * kb)
            cy = y_orta
            el_x = int(2.2 * kb)
            el_y = y_orta

        if adim <= 3:
            r_dis = self._px(8 + adim * 6)
            r_ic = self._px(4 + adim * 3)
            self.canvas.create_oval(el_x - r_dis, el_y - r_dis, el_x + r_dis, el_y + r_dis, fill="#FF00FF", outline="#00F0F0", width=self._px(2))
            self.canvas.create_oval(el_x - r_ic, el_y - r_ic, el_x + r_ic, el_y + r_ic, fill="#FFFFFF", outline="")
        else:
            if adim <= 10:
                daralma = 1.0 - max(0, adim - 7) * 0.12
            else:
                daralma = max(0.15, 0.65 - (adim - 10) * 0.25)

            dis_yarim = int((2.0 * kb) * daralma)
            orta_yarim = int((1.35 * kb) * daralma)
            ic_yarim = int((0.75 * kb) * daralma)

            dis_renk = "#FF00FF" if adim % 2 == 0 else "#00F0F0"
            orta_renk = "#F0F000" if adim % 2 == 0 else "#FF66FF"

            self.canvas.create_polygon(
                el_x, el_y - int(dis_yarim * 0.45),
                tahta_w, max(y_ust, el_y - dis_yarim),
                tahta_w, min(y_alt, el_y + dis_yarim),
                el_x, el_y + int(dis_yarim * 0.45),
                fill=dis_renk, outline=""
            )
            self.canvas.create_polygon(
                el_x, el_y - int(orta_yarim * 0.45),
                tahta_w, max(y_ust, el_y - orta_yarim),
                tahta_w, min(y_alt, el_y + orta_yarim),
                el_x, el_y + int(orta_yarim * 0.45),
                fill=orta_renk, outline=""
            )
            self.canvas.create_polygon(
                el_x, el_y - int(ic_yarim * 0.4),
                tahta_w, max(y_ust, el_y - ic_yarim),
                tahta_w, min(y_alt, el_y + ic_yarim),
                el_x, el_y + int(ic_yarim * 0.4),
                fill="#FFFFFF", outline=""
            )

            r_parlama = int(ic_yarim * 0.9) + self._px(4)
            self.canvas.create_oval(
                el_x - r_parlama, el_y - r_parlama,
                el_x + r_parlama, el_y + r_parlama,
                fill="#FFFFFF", outline="#F0F000", width=self._px(2)
            )
            for k in range(5):
                kx = el_x + int(((tahta_w - el_x) * ((k * 37 + adim * 23) % 100)) / 100.0)
                ky = y_ust + int(((y_alt - y_ust) * ((k * 53 + adim * 19) % 100)) / 100.0)
                kr = self._px(3 if (k + adim) % 2 == 0 else 2)
                k_renk = "#F0F000" if k % 2 == 0 else "#00F0F0"
                self.canvas.create_oval(kx - kr, ky - kr, kx + kr, ky + kr, fill=k_renk, outline="#FFFFFF")

        if sprite_bilgi:
            self.canvas.create_image(cx, cy, image=self.ms_aktif_photo, anchor="center")

    def _philosopher_stone_animasyonu_ciz(self, kb):
        adim = getattr(self, "philosopher_stone_anim_adimi", 0)
        if adim <= 0:
            return

        tahta_w = GENISLIK * kb
        tahta_h = YUKSEKLIK * kb
        merkez_x = tahta_w // 2
        merkez_y = int(tahta_h * 0.44)

        element_renkleri = ["#FF4444", "#00F0F0", "#00F000", "#F0F000", "#FF66CC"]

        yari_cap = int(kb * (1.2 + min(adim, 8) * 0.32))
        self.canvas.create_oval(
            merkez_x - yari_cap, merkez_y - yari_cap,
            merkez_x + yari_cap, merkez_y + yari_cap,
            outline="#FF66CC", width=self._px(2), dash=(self._px(5), self._px(3))
        )
        ic_cap = int(yari_cap * 0.68)
        self.canvas.create_oval(
            merkez_x - ic_cap, merkez_y - ic_cap,
            merkez_x + ic_cap, merkez_y + ic_cap,
            outline="#00F0F0", width=self._px(1)
        )

        for idx, renk in enumerate(element_renkleri):
            aci = (idx * (2 * math.pi / 5)) + (adim * 0.42)
            ox = merkez_x + int(math.cos(aci) * yari_cap)
            oy = merkez_y + int(math.sin(aci) * yari_cap)
            r_kure = self._px(6)
            self.canvas.create_oval(
                ox - r_kure, oy - r_kure, ox + r_kure, oy + r_kure,
                fill=renk, outline="#FFFFFF", width=self._px(1)
            )

        kareler = self._philosopher_stone_kareleri_hazirla(int(round(4.4 * kb)))
        if kareler:
            photo, sw, sh = kareler[(adim - 1) % len(kareler)]
            self.ps_aktif_photo = photo
            suzulus_y = merkez_y + int(math.sin(adim * 0.6) * self._px(4))
            self.canvas.create_image(merkez_x, suzulus_y, image=self.ps_aktif_photo, anchor="center")

        yazi_y = merkez_y + yari_cap + self._px(18)
        p2 = self._px(2)
        self.canvas.create_text(
            merkez_x + p2, yazi_y + p2,
            text="PHILOSOPHER'S STONE!", fill="#000000", font=("Arial", self._px(13), "bold")
        )
        self.canvas.create_text(
            merkez_x, yazi_y,
            text="PHILOSOPHER'S STONE!", fill="#FF66CC", font=("Arial", self._px(13), "bold")
        )
        self.canvas.create_text(
            merkez_x, yazi_y + self._px(18),
            text="4 I + 4 O + 4 (.)  |  0.8x HIZ", fill="#F0F000", font=("Arial", self._px(9), "bold")
        )

    def _sutunlu_bicak_ciz(self, kb, orta_x1, uc_y):
        """4 sütun (3, 4, 5, 6) genişliğinde piksel-art sütunlu bıçak çizer."""
        bicak_matrisi = [
            [0, 0, 1, 1],
            [0, 0, 1, 1],
            [0, 0, 1, 1],
            [0, 0, 0, 1],
            [1, 1, 1, 1],
            [1, 2, 2, 1],
            [1, 2, 2, 1],
            [1, 2, 2, 1],
            [1, 2, 2, 1],
            [0, 1, 2, 1],
            [0, 1, 2, 1],
            [0, 0, 1, 1],
        ]

        satir_h = max(self._px(10), int(round(kb * 0.65)))
        toplam_h = len(bicak_matrisi) * satir_h
        ust_y = uc_y - toplam_h
        p1 = self._px(1)

        for r_idx, satir in enumerate(bicak_matrisi):
            y1 = ust_y + r_idx * satir_h
            y2 = y1 + satir_h
            if y2 < 0:
                continue
            for c_idx, hucre in enumerate(satir):
                if hucre == 0:
                    continue
                x1 = orta_x1 + c_idx * kb
                x2 = x1 + kb
                if hucre == 1:
                    dolgu = "#5b7088" if r_idx <= 3 else "#E8F4FF"
                    kenar = "#111822"
                else:
                    dolgu = "#7FA8CC"
                    kenar = "#3C5875"

                self.canvas.create_rectangle(
                    x1 + p1, y1 + p1, x2 - p1, y2 - p1,
                    fill=dolgu, outline=kenar, width=p1
                )

    def _sakuya_world_animasyonu_ciz(self, kb, negatif=False):
        tahta_w = GENISLIK * kb
        tahta_h = YUKSEKLIK * kb
        merkez_x = tahta_w // 2
        merkez_y = int(tahta_h * 0.45)

        intro_adim = getattr(self, "sakuya_zaman_intro_adimi", 0)
        if intro_adim > 0:
            # Za Warudo zaman bükülmesi şok dalgası halkaları
            if intro_adim <= 10:
                sok_r = int(kb * (0.7 + intro_adim * 1.45))
            else:
                sok_r = int(kb * max(1.2, 14.5 - (intro_adim - 10) * 3.1))

            dis_halka_renk = "#FF0055" if negatif else "#00FFFF"
            ic_halka_renk = "#0033FF" if negatif else "#FFFF00"

            self.canvas.create_oval(
                merkez_x - sok_r, merkez_y - sok_r,
                merkez_x + sok_r, merkez_y + sok_r,
                outline=dis_halka_renk, width=self._px(5)
            )
            ic_sok_r = max(self._px(8), int(sok_r * 0.72))
            self.canvas.create_oval(
                merkez_x - ic_sok_r, merkez_y - ic_sok_r,
                merkez_x + ic_sok_r, merkez_y + ic_sok_r,
                outline=ic_halka_renk, width=self._px(3)
            )

            for dalga in range(3):
                r = int(kb * (0.9 + intro_adim * 0.42 - dalga * 0.9))
                if r > self._px(10):
                    renk = "#99CCFF" if dalga % 2 == 0 else "#F0F000"
                    if negatif:
                        renk = self._renk_tersle(renk)
                    self.canvas.create_oval(
                        merkez_x - r, merkez_y - r, merkez_x + r, merkez_y + r,
                        outline=renk, width=self._px(2), dash=(self._px(4), self._px(3))
                    )

            saat_r = int(kb * 2.5)
            akrep_renk = self._renk_tersle("#F0F000") if negatif else "#F0F000"
            yelkovan_renk = self._renk_tersle("#99CCFF") if negatif else "#99CCFF"
            self.canvas.create_line(
                merkez_x, merkez_y,
                merkez_x + int(math.cos(-math.pi / 3) * saat_r * 0.65),
                merkez_y + int(math.sin(-math.pi / 3) * saat_r * 0.65),
                fill=akrep_renk, width=self._px(3)
            )
            self.canvas.create_line(
                merkez_x, merkez_y,
                merkez_x + int(math.cos(math.pi / 6) * saat_r * 0.9),
                merkez_y + int(math.sin(math.pi / 6) * saat_r * 0.9),
                fill=yelkovan_renk, width=self._px(2)
            )

            watch_sprite = self._sakuya_watch_sprite_hazirla(int(round(4.6 * kb)), negatif=negatif)
            if watch_sprite:
                photo, sw, sh = watch_sprite
                self.sakuya_watch_photo = photo
                self.canvas.create_image(merkez_x, merkez_y, image=self.sakuya_watch_photo, anchor="center")

            p2 = self._px(2)
            yazi_y = merkez_y + int(kb * 3.1)
            golge_renk = "#FFFFFF" if negatif else "#000000"
            ana_yazi_renk = self._renk_tersle("#99CCFF") if negatif else "#99CCFF"
            alt_yazi_renk = self._renk_tersle("#F0F000") if negatif else "#F0F000"

            self.canvas.create_text(
                merkez_x + p2, yazi_y + p2,
                text="SAKUYA'S WORLD!", fill=golge_renk, font=("Arial", self._px(15), "bold")
            )
            self.canvas.create_text(
                merkez_x, yazi_y,
                text="SAKUYA'S WORLD!", fill=ana_yazi_renk, font=("Arial", self._px(15), "bold")
            )
            self.canvas.create_text(
                merkez_x, yazi_y + self._px(19),
                text="ZAMAN DURDU (13 SANİYE)", fill=alt_yazi_renk, font=("Arial", self._px(9), "bold")
            )
            return

        if getattr(self, "sakuya_zaman_durdurma_aktif", False):
            kalan = max(0.0, self.sakuya_zaman_bitis - time.time())
            self.canvas.create_rectangle(
                self._px(2), self._px(2), tahta_w - self._px(2), tahta_h - self._px(2),
                outline="#99CCFF", width=self._px(2), dash=(self._px(6), self._px(4))
            )
            p1 = self._px(1)
            bilgi_txt = f"⏱ ZAMAN DURDU: {kalan:.1f}s"
            self.canvas.create_text(
                merkez_x + p1, self._px(14) + p1,
                text=bilgi_txt, fill="#000000", font=("Arial", self._px(10), "bold")
            )
            self.canvas.create_text(
                merkez_x, self._px(14),
                text=bilgi_txt, fill="#99CCFF", font=("Arial", self._px(10), "bold")
            )

        bicak_adim = getattr(self, "sakuya_bicak_adimi", 0)
        if bicak_adim > 0:
            orta_x1 = 3 * kb
            orta_x2 = 7 * kb

            kesim_alt_y = tahta_h if bicak_adim < 6 else min(tahta_h, int(self.sakuya_bicak_y * kb))
            self.canvas.create_rectangle(
                orta_x1, 0, orta_x2, kesim_alt_y,
                fill="#1d2733", outline="#99CCFF", width=self._px(1)
            )

            if bicak_adim <= 7:
                throw_sprite = self._sakuya_throw_sprite_hazirla(int(round(4.6 * kb)))
                if throw_sprite:
                    photo, sw, sh = throw_sprite
                    self.sakuya_throw_photo = photo
                    ty = int(kb * 2.5) - (max(0, bicak_adim - 5) * self._px(18))
                    self.canvas.create_image(merkez_x, ty, image=self.sakuya_throw_photo, anchor="center")

            if bicak_adim >= 6:
                uc_y = int(self.sakuya_bicak_y * kb)

                self.canvas.create_rectangle(
                    orta_x1 + self._px(2), 0,
                    orta_x2 - self._px(2), min(tahta_h, uc_y),
                    fill="#263849", outline=""
                )
                for c in (3, 4, 5, 6):
                    cx_line = c * kb + kb // 2
                    self.canvas.create_line(
                        cx_line, 0, cx_line, min(tahta_h, uc_y),
                        fill="#FFFFFF" if bicak_adim % 2 == 0 else "#99CCFF",
                        width=self._px(2)
                    )

                self._sutunlu_bicak_ciz(kb, orta_x1, uc_y)

                for s in range(4):
                    sx = orta_x1 + int(((s + 0.5) / 4.0) * (4 * kb))
                    sy = min(tahta_h - self._px(4), uc_y)
                    sr = self._px(4 if (s + bicak_adim) % 2 == 0 else 2)
                    self.canvas.create_oval(
                        sx - sr, sy - sr, sx + sr, sy + sr,
                        fill="#FFFFFF", outline="#00F0F0"
                    )

        if time.time() < getattr(self, "sakuya_devam_yazi_bitis", 0.0):
            yazi_y = int(kb * 5.7)
            kutu_yarim_w = int(kb * 4.65)
            kutu_yarim_h = self._px(15)
            self.canvas.create_rectangle(
                merkez_x - kutu_yarim_w, yazi_y - kutu_yarim_h,
                merkez_x + kutu_yarim_w, yazi_y + kutu_yarim_h,
                fill="#0b1320", outline="#99CCFF", width=self._px(1)
            )
            p1 = self._px(1)
            repligi = "And so, time moves again."
            self.canvas.create_text(
                merkez_x + p1, yazi_y + p1,
                text=repligi, fill="#000000", font=("Georgia", self._px(11), "bold italic")
            )
            self.canvas.create_text(
                merkez_x, yazi_y,
                text=repligi, fill="#E8F4FF", font=("Georgia", self._px(11), "bold italic")
            )

    def ciz(self):
        if not self.aktif_oyun_ekrani:
            return

        negatif = self._za_warudo_negatif_aktif_mi()
        self._za_warudo_tema_guncelle(negatif)

        self.canvas.delete("all")
        kb = self.kare_boyutu

        if negatif:
            izgara_renk = self._renk_tersle('#1a1a1a')
        elif getattr(self, "sakuya_zaman_durdurma_aktif", False):
            izgara_renk = '#1a2433'
        else:
            izgara_renk = '#1a1a1a'

        for i in range(1, GENISLIK):
            self.canvas.create_line(i * kb, 0, i * kb, YUKSEKLIK * kb, fill=izgara_renk)
        for i in range(1, YUKSEKLIK):
            self.canvas.create_line(0, i * kb, GENISLIK * kb, i * kb, fill=izgara_renk)

        p4 = self._px(4)
        iz_renk = self._renk_tersle('#2a2a2a') if negatif else '#2a2a2a'
        for x, y_bas, y_bit, renk in self.iz_efekti:
            x1 = x * kb + p4
            x2 = (x + 1) * kb - p4
            y1 = y_bas * kb
            y2 = y_bit * kb
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=iz_renk, outline='')

        for y in range(YUKSEKLIK):
            for x in range(GENISLIK):
                if self.tahta[y][x]:
                    self.kare_ciz(self.canvas, x, y, self.tahta[y][x], negatif=negatif)

        if self.kirilma_catlaklari:
            catlak_renk = self._renk_tersle('#111111') if negatif else '#111111'
            parlak_catlak = self._renk_tersle('#00F0F0') if negatif else '#00F0F0'
            for x1, y1, x2, y2 in self.kirilma_catlaklari:
                self.canvas.create_line(
                    x1 * kb, y1 * kb, x2 * kb, y2 * kb,
                    fill=catlak_renk, width=self._px(3)
                )
                self.canvas.create_line(
                    x1 * kb, y1 * kb, x2 * kb, y2 * kb,
                    fill=parlak_catlak, width=self._px(1)
                )

        if self.kirilma_parcalari:
            kenar_renk = self._renk_tersle('#FFFFFF') if negatif else '#111111'
            for p in self.kirilma_parcalari:
                oran = max(0.2, 1.0 - (p["yasam"] / p["max_yasam"]))
                r = p["boyut"] * kb * oran
                cx = p["x"] * kb
                cy = p["y"] * kb
                aci = p["aci"]
                noktalar = []
                for k in range(4):
                    a = aci + k * (math.pi / 2.0) + (0.35 if k % 2 == 0 else -0.25)
                    uzunluk = r * (1.15 if k % 2 == 0 else 0.72)
                    noktalar.extend([cx + math.cos(a) * uzunluk, cy + math.sin(a) * uzunluk])
                dolgu = self._renk_tersle(p["renk"]) if negatif else p["renk"]
                self.canvas.create_polygon(noktalar, fill=dolgu, outline=kenar_renk, width=self._px(1))

        if not self.oyun_bitti and (not self.animasyon_aktif or getattr(self, "sakuya_zaman_intro_adimi", 0) > 0) and hasattr(self, 'aktif_sekil'):
            hayalet_y = self.hayalet_y_hesapla()
            for y, satir in enumerate(self.aktif_sekil):
                for x, hucre in enumerate(satir):
                    if hucre:
                        self.kare_ciz(self.canvas, self.tas_x + x, hayalet_y + y, self.aktif_renk, sadece_cerceve=True, negatif=negatif)
                        self.kare_ciz(self.canvas, self.tas_x + x, self.tas_y + y, self.aktif_renk, negatif=negatif)

        self._master_spark_animasyonu_ciz(kb)
        self._philosopher_stone_animasyonu_ciz(kb)
        self._sakuya_world_animasyonu_ciz(kb, negatif=negatif)

        if self.aktif_combo_yazisi and not self.duraklatildi:
            merkez_x = (GENISLIK * kb) // 2
            merkez_y = (YUKSEKLIK * kb) // 3
            renk = "#F0F000" if self.combo_sayaci < 7 else "#FF44FF"
            if negatif:
                renk = self._renk_tersle(renk)
            golge_renk = "#FFFFFF" if negatif else "#000000"
            p2 = self._px(2)
            self.canvas.create_text(merkez_x + p2, merkez_y + p2, text=self.aktif_combo_yazisi, fill=golge_renk, font=("Arial", self._px(22), "bold"))
            self.canvas.create_text(merkez_x, merkez_y, text=self.aktif_combo_yazisi, fill=renk, font=("Arial", self._px(22), "bold"))

    def dongu(self):
        if self.aktif_oyun_ekrani and not self.oyun_bitti:
            if not self.duraklatildi and not self.animasyon_aktif and not self.sakuya_zaman_durdurma_aktif:
                self.hareket(0, 1)
            self.dongu_id = self.root.after(self._efektif_hiz_ms(), self.dongu)


if __name__ == "__main__":
    pencere = tk.Tk()
    app = TetrisApp(pencere)
    pencere.mainloop()