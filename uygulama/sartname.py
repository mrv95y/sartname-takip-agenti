"""Şartname dosyasını numaralı maddelere ayırır."""
import io
import re

BASLIK = re.compile(r"^#*\s*(\d{1,2})\.?\s+([^\d\s].{2,80})$")
MADDE = re.compile(r"^(?:madde\s+)?(\d{1,2}(?:\.\d{1,3}){1,3})[.)]?[ \t]+(\S.*)$", re.I)


def metin_oku(ad: str, icerik: bytes) -> str:
    uzanti = ad.lower().rsplit(".", 1)[-1]
    if uzanti == "pdf":
        from pypdf import PdfReader
        return "\n".join(s.extract_text() or "" for s in PdfReader(io.BytesIO(icerik)).pages)
    if uzanti == "docx":
        from docx import Document
        return "\n".join(p.text for p in Document(io.BytesIO(icerik)).paragraphs)
    if uzanti in ("md", "txt"):
        return icerik.decode("utf-8-sig", errors="replace")
    raise ValueError("Yalnızca .pdf, .docx, .md ve .txt dosyaları okunabilir.")


def ayristir(metin: str) -> list[dict]:
    maddeler, bolum, acik = [], "", None
    for satir in (s.strip() for s in metin.splitlines()):
        if not satir:
            continue
        if m := MADDE.match(satir):
            acik = {"no": m[1], "bolum": bolum, "metin": m[2].strip()}
            maddeler.append(acik)
        elif (b := BASLIK.match(satir)) and not satir.endswith((".", ";", ",")):
            bolum, acik = b[2].strip(), None
        elif acik and not satir.startswith(("#", ">")):
            acik["metin"] += " " + satir
    gorulen = set()
    tekil = [m for m in maddeler if not (m["no"] in gorulen or gorulen.add(m["no"]))]
    if not tekil:
        raise ValueError("Belgede '3.2 ...' biçiminde numaralı madde bulunamadı.")
    return tekil
