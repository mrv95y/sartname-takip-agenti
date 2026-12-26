"""Hybrid search: kelime (BM25) ve anlam (embedding) aramasını birleştirir."""
import hashlib
import math
import re
from collections import Counter

import numpy as np

from . import ayar

DURAK = set("ve ile bir bu şu o için ne neler nedir nasıl kadar hangi mi mı mu mü da de en her olan "
            "gerekiyor ilgili şartnamede var olarak".split())


def kucult(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def kelimeler(s: str) -> list[str]:
    # Türkçe ekler sonda geldiği için ilk 5 harf kaba bir kök görevi görür.
    return [k[:5] for k in re.findall(r"[a-zçğıöşü0-9]+", kucult(s).replace("â", "a")) if k not in DURAK]


def kelime_aramasi(maddeler, kelime) -> list[str]:
    """Bugünkü yöntem: kelimenin aynen geçtiği maddeler (Ctrl+F)."""
    return [m["no"] for m in maddeler if kucult(kelime) in kucult(m["metin"])]


class Arama:
    def __init__(self, maddeler, gomucu=None):
        self.maddeler, self.gomucu = maddeler, gomucu
        self.belgeler = [kelimeler(m["bolum"] + " " + m["metin"]) for m in maddeler]
        self.df = Counter(k for b in self.belgeler for k in set(b))
        self.ort = sum(map(len, self.belgeler)) / max(1, len(maddeler))
        self.vektor = None

    def _bm25(self, sorgu):
        n, puan = len(self.belgeler), []
        for b in self.belgeler:
            tf, p = Counter(b), 0.0
            for k in set(kelimeler(sorgu)):
                if tf[k]:
                    idf = math.log(1 + (n - self.df[k] + .5) / (self.df[k] + .5))
                    p += idf * tf[k] * 2.5 / (tf[k] + 1.5 * (.25 + .75 * len(b) / self.ort))
            puan.append(p)
        return [i for i in sorted(range(n), key=lambda i: -puan[i]) if puan[i] > 0]

    def _vektorler(self):
        if self.vektor is None:
            metin = [f"title: {m['bolum']} | text: {m['metin']}" for m in self.maddeler]
            ozet = hashlib.sha256((ayar.embed_modeli() + "\n".join(metin)).encode()).hexdigest()[:16]
            yol = ayar.VERI / f"vektor-{ozet}.npy"
            if yol.exists():
                self.vektor = np.load(yol, allow_pickle=False)
            else:
                self.vektor = np.array(self.gomucu(metin), dtype="float32")
                ayar.VERI.mkdir(parents=True, exist_ok=True)
                np.save(yol, self.vektor)
        return self.vektor

    def ara(self, sorgu, adet=10) -> list[dict]:
        siralar = [self._bm25(sorgu)[:25]]
        if self.gomucu:
            v = self._vektorler()
            q = np.array(self.gomucu([f"task: search result | query: {sorgu}"])[0], dtype="float32")
            benzer = v @ q / (np.linalg.norm(v, axis=1) * np.linalg.norm(q) + 1e-9)
            siralar.append([int(i) for i in np.argsort(-benzer)[:25]])
        puan = Counter()  # Reciprocal rank fusion
        for s in siralar:
            for r, i in enumerate(s):
                puan[i] += 1 / (60 + r)
        return [self.maddeler[i] for i, _ in puan.most_common(adet)]
