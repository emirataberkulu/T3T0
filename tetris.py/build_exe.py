import glob
import subprocess
import sys

uzantilar = ("*.mp3", "*.wav", "*.ogg", "*.flac", "*.m4a", "*.png", "*.jpg", "*.jpeg", "*.gif")
ek_veriler = []
for desen in uzantilar:
    for dosya in glob.glob(desen):
        ek_veriler.extend(["--add-data", f"{dosya};."])

komut = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",
    "--onefile",
    "--windowed",
    "--name", "T3T0",
    *ek_veriler,
    "t3t0.py",
]
subprocess.run(komut, check=True)