"""Tek komutla kurulum ve başlatma: python baslat.py

  --ag     Aynı ağdaki ekip arkadaşlarının da bağlanmasına izin verir.
  --olc    Uygulamayı açmaz, test sorularını çalıştırıp puanlar.
"""
import getpass
import os
import subprocess
import sys
import threading
import time
import urllib.request
import venv
import webbrowser
from pathlib import Path

KOK = Path(__file__).resolve().parent
PY = KOK / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def kur():
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 ya da daha yenisi gerekli: https://www.python.org/downloads/")
    if not PY.exists():
        print("İlk kurulum yapılıyor, birkaç dakika sürebilir...")
        venv.create(KOK / ".venv", with_pip=True)
    istek, damga = KOK / "requirements.txt", KOK / ".venv" / "kuruldu.txt"
    if not damga.exists() or damga.read_text() != istek.read_text():
        subprocess.check_call([PY, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", istek])
        damga.write_text(istek.read_text())


def anahtar_iste():
    env = KOK / ".env"
    if env.exists() or os.environ.get("GEMINI_API_KEY") or not sys.stdin.isatty():
        return
    print("\nGemini API anahtarı gerekli. Ücretsiz almak için: https://aistudio.google.com/apikey")
    a = getpass.getpass("Anahtarı yapıştırıp Enter'a basın (ekranda görünmez, boş geçilebilir): ").strip()
    if a:
        env.write_text((KOK / ".env.example").read_text(encoding="utf-8").replace(
            "GEMINI_API_KEY=", f"GEMINI_API_KEY={a}", 1), encoding="utf-8")


def tarayici(port):
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ozet", timeout=1)
            return webbrowser.open(f"http://127.0.0.1:{port}")
        except OSError:
            time.sleep(.5)


if __name__ == "__main__":
    kur()
    anahtar_iste()
    if "--olc" in sys.argv:
        sys.exit(subprocess.call([PY, "-m", "degerlendirme.olc"], cwd=KOK))
    port = os.environ.get("PORT", "8000")
    adres = "0.0.0.0" if "--ag" in sys.argv else "127.0.0.1"
    print(f"\nUygulama açılıyor: http://127.0.0.1:{port}  (kapatmak için Ctrl+C)")
    if "--ag" in sys.argv:
        print("Ekip arkadaşların bu bilgisayarın ağ adresiyle bağlanabilir. Şifre yoktur; yalnızca güvendiğin ağda kullan.")
    if "--tarayicisiz" not in sys.argv:
        threading.Thread(target=tarayici, args=(port,), daemon=True).start()
    try:
        subprocess.call([PY, "-m", "uvicorn", "uygulama.sunucu:olustur", "--factory", "--host", adres,
                         "--port", port, "--log-level", "warning"], cwd=KOK)
    except KeyboardInterrupt:
        pass
