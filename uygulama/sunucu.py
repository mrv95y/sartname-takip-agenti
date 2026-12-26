"""Web sunucusu ve API."""
import json

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import ayar, sartname
from .agent import Agent, AgentHatasi
from .depo import Depo, simdi

STATIK = ayar.KOK / "uygulama" / "statik"
YONETICI = "Proje Yönetimi"


class Soru(BaseModel):
    soru: str = Field(min_length=3, max_length=1000)
    oturum: str = Field("", max_length=64)


class Yapilan(BaseModel):
    ekip: str
    yapilan: str = Field(min_length=5, max_length=4000)


class Karar(BaseModel):
    ekip: str
    metin: str = Field(min_length=5, max_length=1000)


class Ekip(BaseModel):
    ekip: str


def olustur(depo=None, agent=None) -> FastAPI:
    app = FastAPI(title="Şartname Takip Agent'ı")
    depo = depo or Depo()
    agent = agent or Agent(depo)

    @app.exception_handler(AgentHatasi)
    async def _(_r: Request, e: AgentHatasi):
        return JSONResponse({"detail": str(e)}, 503)

    def bul(no):
        if not (m := depo.madde(no)):
            raise HTTPException(404, "Madde bulunamadı.")
        return m

    def yonetici(ekip):
        if ekip != YONETICI:
            raise HTTPException(403, "Bu işlemi yalnızca Proje Yönetimi yapabilir.")

    @app.get("/")
    def ana():
        return FileResponse(STATIK / "index.html")

    @app.get("/api/ozet")
    def ozet():
        risk = depo.sorgu("SELECT * FROM risk ORDER BY id")
        return {"ad": depo.ad(), "ekipler": ayar.EKIPLER, "hazir": bool(agent.istemci), "model": ayar.model(),
                "maddeler": depo.maddeler(),
                "riskler": [{**json.loads(r["icerik"]), "id": r["id"]} for r in risk]}

    @app.get("/api/madde/{no}")
    def madde(no: str):
        return {**bul(no), "kontroller": depo.kontroller(no), "kararlar": depo.kararlar(no)}

    @app.post("/api/sor")
    def sor(g: Soru):
        s = agent.sor(g.soru, g.oturum)
        return {**s, "maddeler": [depo.madde(n) for n in s["maddeler"]]}

    @app.post("/api/madde/{no}/kontrol")
    def kontrol(no: str, g: Yapilan):
        m = bul(no)
        if g.ekip not in (m["ekip"], YONETICI):
            raise HTTPException(403, f"Bu madde {m['ekip']} ekibinin.")
        s = agent.uyum(no, g.yapilan)
        depo.kontrol_ekle(no, g.ekip, g.yapilan, s)
        return s

    @app.post("/api/madde/{no}/kapat")
    def kapat(no: str, g: Ekip):
        yonetici(g.ekip)
        if bul(no)["durum"] != "onay_bekliyor":
            raise HTTPException(409, "Madde ancak son kontrolü 'karşılıyor' ise kapatılabilir.")
        depo.yaz("UPDATE madde SET durum='kapandi' WHERE no=?", no)
        return {"tamam": True}

    @app.post("/api/madde/{no}/ac")
    def ac(no: str, g: Ekip):
        yonetici(g.ekip)
        bul(no)
        depo.yaz("UPDATE madde SET durum='acik' WHERE no=?", no)
        return {"tamam": True}

    @app.post("/api/madde/{no}/karar")
    def karar(no: str, g: Karar):
        yonetici(g.ekip)
        bul(no)
        depo.yaz("INSERT INTO karar(madde_no,metin,zaman) VALUES(?,?,?)", no, g.metin, simdi())
        return {"tamam": True}

    @app.post("/api/riskler")
    def riskler(g: Ekip):
        yonetici(g.ekip)
        bulgular = agent.riskler()
        with depo.bag() as b:
            b.execute("DELETE FROM risk")
            b.executemany("INSERT INTO risk(icerik,zaman) VALUES(?,?)",
                          [(json.dumps(x, ensure_ascii=False), simdi()) for x in bulgular])
        return bulgular

    @app.post("/api/yukle")
    def yukle(ekip: str, dosya: UploadFile = File()):
        yonetici(ekip)
        icerik = dosya.file.read(15_000_001)
        if len(icerik) > 15_000_000:
            raise HTTPException(413, "Dosya 15 MB'tan büyük olamaz.")
        try:
            maddeler = sartname.ayristir(sartname.metin_oku(dosya.filename or "", icerik))
        except ValueError as e:
            raise HTTPException(422, str(e))
        except Exception:
            raise HTTPException(422, "Dosya okunamadı. Bozuk ya da şifreli olabilir.")
        maddeler = agent.ekiplere_ata(maddeler)
        depo.sartname_yukle(dosya.filename, maddeler)
        agent.yenile()
        return {"madde_sayisi": len(maddeler)}

    @app.post("/api/ornek")
    def ornek(g: Ekip):
        yonetici(g.ekip)
        depo.ornegi_yukle()
        agent.yenile()
        return {"tamam": True}

    @app.get("/api/izler")
    def izler():
        return [{**i, "adimlar": json.loads(i["adimlar"])}
                for i in depo.sorgu("SELECT * FROM iz ORDER BY id DESC LIMIT 50")]

    @app.get("/api/olcum")
    def olcum():
        yol = ayar.KOK / "degerlendirme" / "sonuclar.json"
        return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}

    app.mount("/statik", StaticFiles(directory=STATIK), name="statik")
    return app
