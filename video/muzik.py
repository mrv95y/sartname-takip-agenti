"""Video için telifsiz, kodla üretilen sakin arka plan müziği."""
import sys
import wave

import numpy as np

SR, SURE = 44100, float(sys.argv[1])
n = int(SR * SURE)
ses = np.zeros((n, 2))
vurus = 60 / 92


def ekle(t, f, sure, guc, pan=.5, yumusak=.02, sonum=3.0):
    i = int(t * SR)
    if i >= n:
        return
    x = np.arange(min(int(sure * SR), n - i)) / SR
    zarf = np.minimum(1, x / yumusak) * np.exp(-sonum * x / sure) * np.minimum(1, (sure - x) / .05)
    d = (np.sin(2 * np.pi * f * x) + .28 * np.sin(4 * np.pi * f * x) + .1 * np.sin(6 * np.pi * f * x)) * zarf * guc
    ses[i:i + len(d), 0] += d * (1 - pan)
    ses[i:i + len(d), 1] += d * pan


nota = lambda m: 440 * 2 ** ((m - 69) / 12)
akorlar = [(50, [62, 66, 69, 73]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74]), (45, [61, 64, 69, 73])]
olcu = 0
while olcu * 4 * vurus < SURE:
    t0 = olcu * 4 * vurus
    bas, akor = akorlar[olcu % 4]
    for k, m in enumerate(akor):
        ekle(t0, nota(m - 12), 4.4 * vurus, .09, .3 + .13 * k, .5, 1.0)
    for v in (0, 2, 2.5):
        ekle(t0 + v * vurus, nota(bas - 12), 1.4 * vurus, .26, .5, .01, 2.5)
    if olcu >= 2:
        for s in range(8):
            ekle(t0 + s * vurus / 2, nota(akor[[0, 2, 1, 3, 2, 1, 3, 2][s]] + 12), vurus, .075, .25 + .5 * (s % 2), .004, 6)
    olcu += 1
for g, k in ((.29, .3), (.43, .2)):
    d = int(g * SR)
    ses[d:] += ses[:-d, ::-1] * k
kenar = np.minimum(1, np.minimum(np.arange(n) / SR / 1.0, (n - np.arange(n)) / SR / 2.5))
ses = ses * kenar[:, None]
ses = ses / np.abs(ses).max() * .8
with wave.open("varlik/muzik.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((ses * 32767).astype("<i2").tobytes())
