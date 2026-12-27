"""Tek komutla kurulum ve başlatma: python baslat.py

  --ag     Aynı ağdaki ekip arkadaşlarının da bağlanmasına izin verir.
  --olc    Uygulamayı açmaz, test sorularını çalıştırıp puanlar.
"""
import getpass
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import venv
import webbrowser
from pathlib import Path

KOK = Path(__file__).resolve().parent
PY = KOK / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

MODELLER = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1"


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


def anahtar_durumu(a):
    """True: geçerli, False: Google reddetti, None: şu anda anlaşılamadı (örneğin internet yok)."""
    istek = urllib.request.Request(MODELLER, headers={"x-goog-api-key": a})
    try:
        urllib.request.urlopen(istek, timeout=15).close()
        return True
    except urllib.error.HTTPError as e:
        return False if e.code in (400, 401, 403) else None
    except (OSError, ValueError):
        return None


def anahtar_iste():
    """Anahtar yoksa ya da geçersizse sorar, denetler ve .env dosyasına yazar."""
    env = KOK / ".env"
    if os.environ.get("GEMINI_API_KEY") or not sys.stdin.isatty():
        return
    metin = (env if env.exists() else KOK / ".env.example").read_text(encoding="utf-8-sig")
    m = re.search(r"^GEMINI_API_KEY=(.*)$", metin, re.M)
    eski = m[1].strip().strip("\"'") if m else ""
    if eski and anahtar_durumu(eski) is not False:
        return
    if eski:
        print("\nKayıtlı Gemini anahtarı geçersiz, yeniden girilmesi gerekiyor.")
    print("\nGemini API anahtarı gerekli. Ücretsiz almak için: https://aistudio.google.com/apikey")
    print("Anahtarı kopyalayıp bu pencerede bir kez sağ tıklayın, sonra Enter'a basın.")
    for _ in range(5):
        a = re.sub(r"[^A-Za-z0-9._-]", "", getpass.getpass("Anahtar (ekranda görünmez, boş geçilebilir): "))
        if not a:
            print("Anahtar girilmedi. Uygulama yapay zekâ özellikleri kapalı olarak açılacak.")
            return
        print(f"{len(a)} karakter alındı, kontrol ediliyor...")
        if anahtar_durumu(a) is False:
            print("Bu anahtar geçersiz. Yeniden kopyalayıp yalnızca bir kez yapıştırın.\n")
            continue
        satir = f"GEMINI_API_KEY={a}"
        metin = re.sub(r"^GEMINI_API_KEY=.*$", satir, metin, count=1, flags=re.M) if m else f"{satir}\n{metin}"
        env.write_text(metin, encoding="utf-8")
        print("Anahtar kaydedildi.")
        return
    print("Geçerli bir anahtar girilmedi. Yapay zekâ özellikleri çalışmayacak.")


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
