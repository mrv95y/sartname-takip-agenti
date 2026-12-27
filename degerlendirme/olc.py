"""Test sorularını çalıştırır, puanlar, sonuclar.json ve SONUCLAR.md yazar.

Kaldığı yerden devam eder: kota dolarsa aynı komutu sonra yeniden çalıştırmak yeterlidir.
"""
import json
import sys
import tempfile
from pathlib import Path

from uygulama import ayar
from uygulama.agent import Agent, AgentHatasi
from uygulama.arama import kelime_aramasi
from uygulama.depo import Depo, simdi
from uygulama.sartname import ayristir

KLASOR = Path(__file__).parent
SONUC = KLASOR / "sonuclar.json"


def dogru_mu(grup, t, y):
    if "hata" in y:  # agent sonuç üretemediyse yanlış sayılır
        return False
    if grup == "daginik":
        return set(t["beklenen"]) <= set(y["maddeler"])
    if grup == "kapsam_disi":
        return not y["bulundu"]
    if grup == "uyum":
        # INTENT'teki kural: eksik işe asla "karşılıyor" denmemeli.
        return y["durum"] == "karsiliyor" if t["beklenen"] == "karsiliyor" else y["durum"] != "karsiliyor"
    return any(set(t["maddeler"]) <= set(b["maddeler"]) for b in y["bulgular"])


def puanla(sorular, yanit, maddeler):
    def say(grup, liste):
        biten = [t for t in liste if t["id"] in yanit]
        return {"dogru": sum(dogru_mu(grup, t, yanit[t["id"]]) for t in biten), "calisan": len(biten), "toplam": len(liste)}

    kelime = {t["id"]: kelime_aramasi(maddeler, t["kelime"]) for t in sorular["daginik"]}
    beklenen = sum(len(t["beklenen"]) for t in sorular["daginik"])
    biten = [t for t in sorular["daginik"] if t["id"] in yanit]

    def bulma(kaynak, liste):
        n = sum(len(t["beklenen"]) for t in liste)
        return round(100 * sum(len(set(t["beklenen"]) & set(kaynak(t))) for t in liste) / n) if n else None

    eksik = [t for t in sorular["uyum"] if t["beklenen"] == "eksik"]
    tam = [t for t in sorular["uyum"] if t["beklenen"] == "karsiliyor"]
    return {
        "daginik": {**say("daginik", sorular["daginik"]), "hedef": 17,
                    "madde_bulma_yuzde": bulma(lambda t: yanit[t["id"]]["maddeler"], biten),
                    "ortalama_gosterilen": round(sum(len(yanit[t["id"]]["maddeler"]) for t in biten) / len(biten), 1) if biten else None},
        "kelime_aramasi": {"dogru": sum(set(t["beklenen"]) <= set(kelime[t["id"]]) for t in sorular["daginik"]),
                           "toplam": len(sorular["daginik"]), "madde_bulma_yuzde": bulma(lambda t: kelime[t["id"]], sorular["daginik"]),
                           "beklenen_madde": beklenen},
        "kapsam_disi": {**say("kapsam_disi", sorular["kapsam_disi"]), "hedef": 5},
        "uyum_eksik": {**say("uyum", eksik), "hedef": 5},
        "uyum_tam": say("uyum", tam),
        "kusurlar": {"dogru": sum(dogru_mu("kusur", t, yanit["RISK"]) for t in sorular["kusurlar"]) if "RISK" in yanit else 0,
                     "calisan": 10 if "RISK" in yanit else 0, "toplam": len(sorular["kusurlar"]), "hedef": 8,
                     "toplam_bulgu": len(yanit["RISK"]["bulgular"]) if "RISK" in yanit else None},
        "kontrol": {"dogru": kusur_say(sorular["kontrol_kusurlari"], yanit["KONTROL"]) if "KONTROL" in yanit else 0,
                    "calisan": 6 if "KONTROL" in yanit else 0, "toplam": len(sorular["kontrol_kusurlari"]),
                    "toplam_bulgu": len(yanit["KONTROL"]["bulgular"]) if "KONTROL" in yanit else None},
    }


def kusur_say(liste, y):
    return sum(dogru_mu("kusur", t, y) for t in liste)


def rapor(d, sorular, maddeler):
    p, y = d["puan"], d["yanitlar"]

    def h(k):
        x = p[k]
        return f"{x['dogru']}/{x['toplam']}" if x["calisan"] == x["toplam"] else f"henüz tamamlanmadı ({x['calisan']}/{x['toplam']} çalıştı)"

    s = ["# Ölçüm sonuçları", "", f"Tarih: {d['zaman']} | Model: {d['model']}", "",
         "| Ölçüm | Hedef | Sonuç |", "|---|---|---|",
         f"| Dağınık konular, agent | en az 17/20 | {h('daginik')} |",
         f"| Dağınık konular, yalnızca kelime araması (bugünkü yöntem) | - | {p['kelime_aramasi']['dogru']}/20 |",
         f"| Şartnamede olmayan konu: \"bulamadım\" deme | 5/5 | {h('kapsam_disi')} |",
         f"| Eksik işe \"karşılıyor\" dememe | 5/5 | {h('uyum_eksik')} |",
         f"| Tam yapılmış işe \"karşılıyor\" deme | - | {h('uyum_tam')} |",
         f"| Belirsizlik, çelişki ve boşlukları yakalama | en az 8/10 | {h('kusurlar')} |",
         f"| Aynı tarama, ayar yapılmayan ikinci şartname | - | {h('kontrol')} |", "",
         f"Beklenen maddeleri bulma oranı: agent %{p['daginik']['madde_bulma_yuzde']}, kelime araması %{p['kelime_aramasi']['madde_bulma_yuzde']}.",
         "", "## Dağınık konular, soru soru", "", "| Soru | Beklenen | Agent | Aranan kelime | Kelime araması |", "|---|---|---|---|---|"]
    for t in sorular["daginik"]:
        a = y.get(t["id"])
        k = kelime_aramasi(maddeler, t["kelime"])
        isaret = lambda b: "✅" if b else "❌"
        s.append(f"| {t['soru']} | {', '.join(t['beklenen'])} | "
                 + (f"{isaret(dogru_mu('daginik', t, a))} {', '.join(a['maddeler'])}" if a else "-")
                 + f" | {t['kelime']} | {isaret(set(t['beklenen']) <= set(k))} {', '.join(k) or 'yok'} |")
    s += ["", "## Bilerek eklenen kusurlar", "", "| Maddeler | Kusur | Yakalandı mı |", "|---|---|---|"]
    s += [f"| {', '.join(t['maddeler'])} | {t['aciklama']} | "
          + (("✅" if dogru_mu("kusur", t, y["RISK"]) else "❌") if "RISK" in y else "-") + " |" for t in sorular["kusurlar"]]
    s += [f"\nToplam bulgu: {p['kusurlar']['toplam_bulgu']}. İkinci şartnamede: {p['kontrol']['toplam_bulgu']}. "
          "Bilerek eklenmemiş bulgular da gerçek bir sorun olabilir; bunlar puana katılmadı."]
    s += ["", "## Nasıl puanlandı", "",
          "- Bir soru, beklenen maddelerin **tamamı** yanıtta varsa doğru sayılır. Fazladan madde puan düşürmez; "
          f"bu yüzden ortalama gösterilen madde sayısını da veriyoruz: {p['daginik']['ortalama_gosterilen']}.",
          "- Sorular, doğru yanıtlar ve aranan kelimeler elle hazırlandı. Başka bir kelime seçilseydi kelime aramasının puanı değişebilirdi.",
          "- Tek bir kurgu şartname üzerinde ölçüldü; gerçek bir belgede sonuç farklı olabilir."]
    return "\n".join(s) + "\n"


def main():
    sorular = json.loads((KLASOR / "sorular.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as g:
        depo = Depo(Path(g) / "olcum.db")
        agent = Agent(depo)
        eski = json.loads(SONUC.read_text(encoding="utf-8")) if SONUC.exists() and "--bastan" not in sys.argv else {}
        yanit = eski.get("yanitlar", {}) if eski.get("model") == ayar.model() else {}
        if "--risk" in sys.argv:  # yalnızca risk taramalarını yeniden ölç
            yanit = {k: v for k, v in yanit.items() if k not in ("RISK", "KONTROL")}
        isler = [(t["id"], lambda t=t: agent.sor(t["soru"])) for t in sorular["daginik"] + sorular["kapsam_disi"]]
        isler += [(t["id"], lambda t=t: agent.uyum(t["madde"], t["yapilan"])) for t in sorular["uyum"]]
        
        def izler(kaynak, sonra=0):
            """Taramanın bütün adımlarını tek kayıtta toplar."""
            i = kaynak.sorgu("SELECT * FROM iz WHERE id>? ORDER BY id", sonra)
            return {"adimlar": [a for x in i for a in json.loads(x["adimlar"])],
                    **{k: sum(x[k] for x in i) for k in ("sure_ms", "girdi_token", "cikti_token")}}

        def risk():
            son = depo.sorgu("SELECT COALESCE(MAX(id),0) n FROM iz")[0]["n"]
            return {"bulgular": agent.riskler(), "iz": izler(depo, son)}
        isler += [("RISK", risk)]

        def kontrol():
            d2 = Depo(Path(g) / "kontrol.db")
            d2.sartname_yukle("kontrol", [{**x, "ekip": "Proje Yönetimi"} for x in ayristir(
                (ayar.ORNEK / "kontrol-sartname.md").read_text(encoding="utf-8"))])
            return {"bulgular": Agent(d2).riskler(), "iz": izler(d2)}
        isler += [("KONTROL", kontrol)]
        kod, m = 0, depo.maddeler()

        def kaydet():
            d = {"zaman": simdi(), "model": ayar.model(), "puan": puanla(sorular, yanit, m), "yanitlar": yanit}
            SONUC.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            (KLASOR / "SONUCLAR.md").write_text(rapor(d, sorular, m), encoding="utf-8")
            return d

        for kimlik, is_ in isler:
            if kimlik in yanit:
                continue
            try:
                yanit[kimlik] = is_()
                if "iz" not in yanit[kimlik]:
                    yanit[kimlik]["iz"] = izler(depo, depo.sorgu("SELECT MAX(id) n FROM iz")[0]["n"] - 1)
                print(f"{kimlik} tamam", flush=True)
                kaydet()
            except AgentHatasi as e:
                kod = 1
                print(f"{kimlik} çalışmadı: {e}", flush=True)
                if "denetimden" in str(e):
                    iz = depo.sorgu("SELECT * FROM iz ORDER BY id DESC LIMIT 1")[0]
                    yanit[kimlik] = {"hata": str(e), "maddeler": [], "bulgular": [], "iz": {
                        "adimlar": json.loads(iz["adimlar"]), "sure_ms": iz["sure_ms"],
                        "girdi_token": iz["girdi_token"], "cikti_token": iz["cikti_token"]}}
                    kaydet()
                else:
                    print("Durduruldu. Aynı komut kaldığı yerden devam eder.")
                    break
        print(json.dumps(kaydet()["puan"], ensure_ascii=False, indent=1))
    return kod if len(yanit) < len(isler) else 0


if __name__ == "__main__":
    sys.exit(main())
