"""Uygulamanın ekranlarını, ölçümde kaydedilen GERÇEK agent yanıtlarıyla çeker.

Agent burada yeniden çalıştırılmaz: degerlendirme/sonuclar.json içindeki yanıtlar oynatılır.
Kullanım (proje klasöründe): python -m video.ekran_al
"""
import json
import os
import tempfile
import threading
from pathlib import Path

import uvicorn
from playwright.sync_api import sync_playwright

from uygulama import ayar
from uygulama.depo import Depo
from uygulama.sunucu import olustur

V = Path(__file__).parent / "varlik"
V.mkdir(exist_ok=True)
ayar.VERI = Path(tempfile.mkdtemp())
Y = json.loads((ayar.KOK / "degerlendirme" / os.environ.get("SONUC", "sonuclar.json")).read_text(encoding="utf-8"))["yanitlar"]
S = json.loads((ayar.KOK / "degerlendirme/sorular.json").read_text(encoding="utf-8"))
SORU = next(t for t in S["daginik"] if t["id"] == "D02")
UYUM = next(t for t in S["uyum"] if t["id"] == "U07")
depo = Depo()


def iz(gorev, girdi, kimlik):
    z = Y[kimlik]["iz"]
    depo.iz_ekle(gorev, girdi, z["adimlar"], True, z["sure_ms"], z["girdi_token"], z["cikti_token"])


class Oynat:
    istemci = True

    def sor(self, soru, oturum=""):
        assert soru == SORU["soru"]
        iz("soru-yanitlama", soru, "D02")
        return dict(Y["D02"])

    def uyum(self, no, yapilan):
        assert no == UYUM["madde"] and yapilan == UYUM["yapilan"]
        iz("uyum-kontrolu", yapilan, "U07")
        return Y["U07"]

    def riskler(self):
        return Y["RISK"]["bulgular"]


for t in S["uyum"]:
    if t["id"] != "U07":
        depo.kontrol_ekle(t["madde"], depo.madde(t["madde"])["ekip"], t["yapilan"], Y[t["id"]])
for no in ("2.1", "5.3", "6.4"):
    depo.yaz("UPDATE madde SET durum='kapandi' WHERE no=?", no)
threading.Thread(target=lambda: uvicorn.run(olustur(depo, Oynat()), port=8119, log_level="error"), daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
    s = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
    cek = lambda ad: (s.wait_for_timeout(250), s.screenshot(path=V / f"{ad}.png"))
    s.goto("http://127.0.0.1:8119")
    s.wait_for_selector(".sayilar")
    cek("panel")
    s.click("nav >> text=Soru sor")
    s.fill("#soru", SORU["soru"])
    cek("soru1")
    s.click("#soruform button")
    s.wait_for_selector("article")
    cek("soru2")
    s.click("nav >> text=Maddeler")
    s.click("nav >> text=Panel")
    s.click("[data-ekip='Altyapı ve Güvenlik']")
    s.wait_for_selector("#liste table")
    s.evaluate("scrollTo(0,0)")
    cek("maddeler")
    s.click("[data-madde='5.6']")
    s.fill("#yapilan", UYUM["yapilan"])
    cek("kontrol1")
    s.click("[data-m=kontrol]")
    s.wait_for_selector("text=Son kontrol")
    cek("kontrol2")
    s.click("[data-kapat]")
    s.click("nav >> text=Riskler")
    s.click("[data-is=tara]")
    s.wait_for_selector("article")
    celiski = s.locator("article:has(.celiski)").first
    celiski.evaluate("e => scrollTo(0, e.offsetTop - 150)")
    cek("riskler")
    s.click("nav >> text=Kayıtlar")
    s.locator("details").nth(1).locator("summary").click()
    s.evaluate("scrollTo(0,0)")
    cek("kayitlar")
    b.close()
