"""Ağ gerektirmeyen testler. Gemini'nin yerine yerel bir sahte HTTP sunucusu yanıt verir,
böylece gerçek SDK'nın gönderdiği istekler de sınanır."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient
from google import genai
from google.genai import types

from uygulama import ayar, kancalar, sartname
from uygulama.agent import GOREVLER, Agent, AgentHatasi, beceri
from uygulama.depo import Depo
from uygulama.sunucu import YONETICI, olustur


@pytest.fixture
def depo(tmp_path, monkeypatch):
    monkeypatch.setattr(ayar, "VERI", tmp_path)
    return Depo(tmp_path / "t.db")


@pytest.fixture
def sahte():
    """(istemci, istekler, senaryo): senaryo sıradaki yanıtları tutar."""
    istekler, senaryo = [], []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): ...

        def do_POST(self):
            g = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            kod = 200
            if "embed" in self.path.lower():
                y = {"embeddings": [{"values": [1.0, i / 100] + [0.0] * 6} for i, _ in enumerate(g["requests"])]}
            else:
                istekler.append(g)
                adim = senaryo.pop(0)
                if isinstance(adim, int):
                    kod, y = adim, {"error": {"code": adim, "status": "RESOURCE_EXHAUSTED", "message": "kota"}}
                else:
                    y = {"candidates": [{"content": {"role": "model", "parts": [
                        {"functionCall": {"id": f"c{i}", "name": a, "args": b}, "thoughtSignature": "aW16YQ=="}
                        for i, (a, b) in enumerate(adim)]}, "finishReason": "STOP"}],
                        "usageMetadata": {"promptTokenCount": 100, "candidatesTokenCount": 10}}
            v = json.dumps(y).encode()
            self.send_response(kod)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(v)))
            self.end_headers()
            self.wfile.write(v)

    s = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    c = genai.Client(api_key="test", http_options=types.HttpOptions(
        base_url=f"http://127.0.0.1:{s.server_port}", retry_options=types.HttpRetryOptions(attempts=1)))
    yield c, istekler, senaryo
    s.shutdown()


def uyum(**k):
    return {"durum": "karsiliyor", "gerekce": "g", "eksikler": [], "oneriler": [], "idareye_soru": "", "maddeler": ["2.1"], **k}


def test_ornek_sartname(depo):
    m = depo.maddeler()
    assert len(m) == 65 and all(x["ekip"] in ayar.EKIPLER for x in m)
    s = json.loads((ayar.KOK / "degerlendirme/sorular.json").read_text(encoding="utf-8"))
    nolar = {x["no"] for x in m}
    assert all(set(t["beklenen"]) <= nolar for t in s["daginik"]) and len(s["daginik"]) == 20
    assert [len(s[k]) for k in ("kapsam_disi", "kusurlar", "uyum", "kontrol_kusurlari")] == [5, 10, 10, 6]


def test_ayristirma_cok_satir_ve_hata():
    m = sartname.ayristir("1. Genel\n1.1 İlk satır\ndevamı\nMadde 1.2) İkinci\n")
    assert [(x["no"], x["metin"], x["bolum"]) for x in m] == [("1.1", "İlk satır devamı", "Genel"), ("1.2", "İkinci", "Genel")]
    with pytest.raises(ValueError):
        sartname.ayristir("numarasız metin")


def test_agent_araclari_kullanir_ve_hook_duzeltir(depo, sahte):
    c, istek, senaryo = sahte
    senaryo += [[("sartname_ara", {"sorgu": "yedekleme"}), ("sartname_ara", {"sorgu": "felaket"})],
                [("yanit_sun", {"bulundu": True, "yanit": "y", "maddeler": ["99.9"]})],
                [("yanit_sun", {"bulundu": True, "yanit": "y", "maddeler": ["5.6", "5.7"]})]]
    s = Agent(depo, c).sor("Yedekleme için ne isteniyor?", "o1")
    assert s["maddeler"] == ["5.6", "5.7"]
    son = istek[-1]["contents"]
    assert son[1]["parts"][0]["thoughtSignature"]  # model adımı aynen geri gönderiliyor
    assert len(son[2]["parts"]) == 2 and "REDDEDİLDİ" in json.dumps(son[4], ensure_ascii=False)
    iz = depo.sorgu("SELECT * FROM iz")[0]
    assert iz["basarili"] == 1 and iz["girdi_token"] == 300
    assert [a["tur"] for a in json.loads(iz["adimlar"])] == ["model", "arac", "arac", "hook", "hook"]


def test_madde_oneki_reddedilmez(depo, sahte):
    c, istek, senaryo = sahte
    senaryo += [[("madde_oku", {"nolar": ["Madde 5.6"]})], [("yanit_sun", {"bulundu": True, "yanit": "y", "maddeler": ["Madde 5.6", "5.6."]})]]
    assert Agent(depo, c).sor("Yedekleme?")["maddeler"] == ["5.6"] and len(istek) == 2


def test_konusma_ve_karar_hafizasi(depo, sahte):
    c, istek, senaryo = sahte
    depo.yaz("INSERT INTO karar(madde_no,metin,zaman) VALUES('4.7','Süre 2 yıl sayılacak','z')")
    a = Agent(depo, c)
    for soru in ("Kayıtlar ne kadar saklanır?", "Peki kim silecek?"):
        senaryo += [[("madde_oku", {"nolar": ["4.7"]})], [("yanit_sun", {"bulundu": True, "yanit": "iki yıl", "maddeler": ["4.7"]})]]
        a.sor(soru, "o1")
    assert "Süre 2 yıl sayılacak" in json.dumps(istek[1], ensure_ascii=False)
    assert "Kayıtlar ne kadar saklanır?" in json.dumps(istek[2], ensure_ascii=False)


def test_kota_hatasi_anlasilir(depo, sahte):
    c, _, senaryo = sahte
    senaryo += [429] * 4
    beklenen = []
    with pytest.raises(AgentHatasi, match="kotası"):
        Agent(depo, c, bekle=beklenen.append).sor("Eğitim ne zaman?")
    assert len(beklenen) == 3 and depo.sorgu("SELECT basarili FROM iz")[0]["basarili"] == 0


def test_dongu_sinirli(depo, sahte):
    c, istek, senaryo = sahte
    senaryo += [[("yanit_sun", {"bulundu": True, "yanit": "y", "maddeler": []})]] * 8
    with pytest.raises(AgentHatasi):
        Agent(depo, c).sor("Eğitim ne zaman?")
    assert len(istek) == 8


@pytest.mark.parametrize("sonuc,gecer", [
    (uyum(), True), (uyum(eksikler=["x"]), False), (uyum(durum="eksik"), False),
    (uyum(durum="eksik", eksikler=["x"], oneriler=["y"]), True), (uyum(durum="belirsiz"), False), (uyum(maddeler=["3.1"]), False)])
def test_uyum_kurallari(sonuc, gecer):
    assert (kancalar.uyum_denetle(sonuc, {"2.1", "3.1"}, {"2.1"}) is None) == gecer


def test_metinde_anilan_madde_listede_olmali():
    s = {"bulundu": True, "yanit": "A (Madde 2.1, 3.1). Oran 4.5 olur.", "maddeler": ["2.1"]}
    g = {"2.1", "3.1", "4.5"}
    assert "3.1" in kancalar.yanit_denetle(s, g, g) and "4.5" not in kancalar.yanit_denetle(s, g, g)
    assert kancalar.yanit_denetle({**s, "maddeler": ["2.1", "3.1"]}, g, g) is None


def test_risk_kurallari():
    b = {"tur": "celiski", "maddeler": ["1.1"]}
    assert kancalar.risk_denetle({"bulgular": [b]}, {"1.1"}, {"1.1"})
    assert not kancalar.risk_denetle({"bulgular": [{**b, "tur": "bosluk"}]}, {"1.1"}, {"1.1"})


def test_api_kontrol_onay_akisi(depo, sahte):
    c, _, senaryo = sahte
    api = TestClient(olustur(depo, Agent(depo, c)))
    govde = {"ekip": "Yazılım", "yapilan": "İki dil hazır."}
    eksik = uyum(durum="eksik", eksikler=["x"], oneriler=["y"], maddeler=["3.6"])
    senaryo += [[("uyum_sun", eksik)], [("uyum_sun", uyum(maddeler=["3.6"]))]]
    assert api.post("/api/madde/3.6/kontrol", json={**govde, "ekip": "Test ve Kalite"}).status_code == 403
    assert api.post("/api/madde/3.6/kontrol", json=govde).json()["durum"] == "eksik"
    assert api.post("/api/madde/3.6/kapat", json={"ekip": YONETICI}).status_code == 409
    api.post("/api/madde/3.6/kontrol", json=govde)
    assert api.post("/api/madde/3.6/kapat", json={"ekip": "Yazılım"}).status_code == 403
    assert api.post("/api/madde/3.6/kapat", json={"ekip": YONETICI}).status_code == 200
    assert depo.madde("3.6")["durum"] == "kapandi"


def test_yukleme_ekiplere_dagitir(depo, sahte):
    c, _, senaryo = sahte
    api = TestClient(olustur(depo, Agent(depo, c)))
    senaryo += [[("atamalari_sun", {"atamalar": [{"no": "1.1", "ekip": "Yazılım"}]})],
                [("atamalari_sun", {"atamalar": [{"no": "1.1", "ekip": "Yazılım"}, {"no": "1.2", "ekip": "Test ve Kalite"}]})]]
    r = api.post("/api/yukle", params={"ekip": YONETICI}, files={"dosya": ("s.txt", "1.1 Kod yazılır.\n1.2 Test edilir.")})
    assert r.json() == {"madde_sayisi": 2} and [m["ekip"] for m in depo.maddeler()] == ["Yazılım", "Test ve Kalite"]
    assert api.post("/api/yukle", params={"ekip": YONETICI}, files={"dosya": ("s.pdf", b"bozuk")}).status_code == 422


def test_anahtarsiz_acilir(depo, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    api = TestClient(olustur(depo))
    assert api.get("/").status_code == 200 and api.get("/api/ozet").json()["hazir"] is False
    assert api.post("/api/sor", json={"soru": "Eğitim?"}).status_code == 503


def test_beceriler_var():
    assert all(len(beceri(g)) > 100 for g in GOREVLER)


def test_risk_taramasi_iki_asamali_ve_yedek_modelli(depo, sahte):
    c, istek, senaryo = sahte
    b = {"tur": "belirsiz", "onem": "orta", "baslik": "b", "gerekce": "g", "maddeler": ["3.3"], "idareye_soru": "s"}
    senaryo += [429] + [[("riskleri_sun", {"bulgular": [b]})]] * 5
    senaryo += [[("riskleri_sun", {"bulgular": [{**b, "tur": "celiski", "maddeler": ["4.7", "5.5"]}]})]]
    assert len(Agent(depo, c, bekle=lambda s: None).riskler()) == 2 and not senaryo and len(istek) == 7
    assert all(i["generationConfig"]["thinkingConfig"]["thinking_level"] == "HIGH" for i in istek)
