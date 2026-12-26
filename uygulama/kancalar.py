"""Hook'lar: agent'ın sonucu kullanıcıya gitmeden önce kodla denetlenir.

Her kural bir hata metni döndürür. Hata varsa sonuç reddedilir, metin agent'a
geri verilir ve agent düzeltip yeniden sunar.
"""
import re


def _madde_kurali(nolar, gecerli, okunan):
    yok = [n for n in nolar if n not in gecerli]
    if yok:
        return f"Şartnamede olmayan madde numarası: {', '.join(yok)}. Yalnızca gerçek maddeleri kullan."
    okunmamis = [n for n in nolar if n not in okunan]
    if okunmamis:
        return f"Metnini görmediğin maddeyi kaynak gösterdin: {', '.join(okunmamis)}. Önce madde_oku ile oku."


def yanit_denetle(s, gecerli, okunan):
    if s["bulundu"] and not s["maddeler"]:
        return "Kaynak madde göstermeden 'bulundu' diyemezsin."
    if not s["bulundu"] and s["maddeler"]:
        return "Madde gösteriyorsan bulundu=true olmalı; konu yoksa madde listesini boş bırak."
    if s["bulundu"]:
        anilan = set(re.findall(r"\d+(?:\.\d+)+", " ".join(re.findall(r"Madde\s+[\d., ]+", s["yanit"])))) & set(gecerli)
        if unutulan := sorted(anilan - set(s["maddeler"])):
            return f"Yanıtta andığın ama maddeler listesine koymadığın kaynak var: {', '.join(unutulan)}. Listeye ekle."
    return _madde_kurali(s["maddeler"], gecerli, okunan)


def uyum_denetle(s, gecerli, okunan):
    if s["durum"] == "karsiliyor" and s["eksikler"]:
        return "Eksik listesi doluyken 'karsiliyor' diyemezsin. Durumu 'eksik' ya da 'belirsiz' yap."
    if s["durum"] == "eksik" and not (s["eksikler"] and s["oneriler"]):
        return "'eksik' dediğinde neyin eksik olduğunu ve nasıl karşılanacağını yazmalısın."
    if s["durum"] == "belirsiz" and not s["idareye_soru"].strip() and not s["eksikler"]:
        return "'belirsiz' dediğinde ya hangi bilginin eksik olduğunu ya da İdareye sorulacak soruyu yaz."
    return _madde_kurali(s["maddeler"], gecerli, okunan)


def risk_denetle(s, gecerli, okunan):
    for b in s["bulgular"]:
        if not b["maddeler"]:
            return "Her bulgu en az bir maddeye dayanmalı."
        if b["tur"] == "celiski" and len(set(b["maddeler"])) < 2:
            return f"Çelişki en az iki madde arasında olur: {b['maddeler']}"
        if hata := _madde_kurali(b["maddeler"], gecerli, okunan):
            return hata


def ekip_denetle(s, gecerli, okunan):
    gelen = [a["no"] for a in s["atamalar"]]
    if set(gelen) != set(okunan) or len(gelen) != len(set(gelen)):
        return f"Her madde tam bir kez atanmalı. Beklenen maddeler: {', '.join(sorted(okunan))}"
