"""SQLite: maddeler, durumlar, kontroller, kararlar (hafıza), riskler, işlem kayıtları."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from . import ayar, sartname

SEMA = """
CREATE TABLE IF NOT EXISTS bilgi(anahtar TEXT PRIMARY KEY, deger TEXT);
CREATE TABLE IF NOT EXISTS madde(no TEXT PRIMARY KEY, sira INTEGER, bolum TEXT, metin TEXT, ekip TEXT,
  durum TEXT NOT NULL DEFAULT 'acik');
CREATE TABLE IF NOT EXISTS kontrol(id INTEGER PRIMARY KEY, madde_no TEXT, ekip TEXT, yapilan TEXT,
  sonuc TEXT, zaman TEXT);
CREATE TABLE IF NOT EXISTS karar(id INTEGER PRIMARY KEY, madde_no TEXT, metin TEXT, zaman TEXT);
CREATE TABLE IF NOT EXISTS risk(id INTEGER PRIMARY KEY, icerik TEXT, zaman TEXT);
CREATE TABLE IF NOT EXISTS sohbet(id INTEGER PRIMARY KEY, oturum TEXT, soru TEXT, yanit TEXT, zaman TEXT);
CREATE TABLE IF NOT EXISTS iz(id INTEGER PRIMARY KEY, gorev TEXT, girdi TEXT, adimlar TEXT, basarili INTEGER,
  sure_ms INTEGER, girdi_token INTEGER, cikti_token INTEGER, zaman TEXT);
"""


def simdi() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Depo:
    def __init__(self, yol=None):
        self.yol = str(yol or ayar.VERI / "takip.db")
        if not yol:
            ayar.VERI.mkdir(parents=True, exist_ok=True)
        with self.bag() as b:
            b.executescript(SEMA)
            bos = not b.execute("SELECT 1 FROM madde LIMIT 1").fetchone()
        if bos:
            self.ornegi_yukle()

    @contextmanager
    def bag(self):
        b = sqlite3.connect(self.yol, timeout=10)
        b.row_factory = sqlite3.Row
        try:
            with b:
                yield b
        finally:
            b.close()

    def sorgu(self, sql, *p) -> list[dict]:
        with self.bag() as b:
            return [dict(r) for r in b.execute(sql, p)]

    def yaz(self, sql, *p) -> int:
        with self.bag() as b:
            return b.execute(sql, p).lastrowid

    def ornegi_yukle(self):
        maddeler = sartname.ayristir((ayar.ORNEK / "sartname.md").read_text(encoding="utf-8"))
        ekip = {no: e for e, nolar in json.loads(
            (ayar.ORNEK / "ekipler.json").read_text(encoding="utf-8")).items() for no in nolar}
        self.sartname_yukle("Örnek şartname (kurgu)", [{**m, "ekip": ekip[m["no"]]} for m in maddeler])

    def sartname_yukle(self, ad, maddeler):
        with self.bag() as b:
            for t in ("madde", "kontrol", "karar", "risk", "sohbet", "iz"):
                b.execute(f"DELETE FROM {t}")
            b.executemany("INSERT INTO madde(no,sira,bolum,metin,ekip) VALUES(?,?,?,?,?)",
                          [(m["no"], i, m["bolum"], m["metin"], m["ekip"]) for i, m in enumerate(maddeler)])
            b.execute("INSERT OR REPLACE INTO bilgi VALUES('ad',?)", (ad,))

    def ad(self):
        return self.sorgu("SELECT deger FROM bilgi WHERE anahtar='ad'")[0]["deger"]

    def maddeler(self):
        return self.sorgu("SELECT * FROM madde ORDER BY sira")

    def madde(self, no):
        r = self.sorgu("SELECT * FROM madde WHERE no=?", no)
        return r[0] if r else None

    def kararlar(self, no):
        return self.sorgu("SELECT * FROM karar WHERE madde_no=? ORDER BY id", no)

    def kontroller(self, no):
        r = self.sorgu("SELECT * FROM kontrol WHERE madde_no=? ORDER BY id DESC", no)
        return [{**k, "sonuc": json.loads(k["sonuc"])} for k in r]

    def kontrol_ekle(self, no, ekip, yapilan, sonuc):
        with self.bag() as b:
            b.execute("INSERT INTO kontrol(madde_no,ekip,yapilan,sonuc,zaman) VALUES(?,?,?,?,?)",
                      (no, ekip, yapilan, json.dumps(sonuc, ensure_ascii=False), simdi()))
            b.execute("UPDATE madde SET durum=? WHERE no=?",
                      ({"karsiliyor": "onay_bekliyor"}.get(sonuc["durum"], sonuc["durum"]), no))

    def iz_ekle(self, gorev, girdi, adimlar, basarili, sure, gt, ct):
        self.yaz("INSERT INTO iz(gorev,girdi,adimlar,basarili,sure_ms,girdi_token,cikti_token,zaman) "
                 "VALUES(?,?,?,?,?,?,?,?)", gorev, girdi, json.dumps(adimlar, ensure_ascii=False),
                 int(basarili), sure, gt, ct, simdi())
