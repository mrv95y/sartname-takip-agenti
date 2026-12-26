"""Ölçüm sonuçlarından HyperFrames kompozisyonunu (index.html) üretir."""
import json
import os
from pathlib import Path

K = Path(__file__).parent
P = json.loads((K.parent / "degerlendirme" / os.environ.get("SONUC", "sonuclar.json")).read_text(encoding="utf-8"))["puan"]
o = lambda k: f"{P[k]['dogru']}/{P[k]['toplam']}"
# (süre, [görüntüler], altyazı, [yakınlaşma ölçeği, x%, y%])
S = [
    (5.5, None, "Büyük projelerde aynı konu şartnamenin farklı bölümlerine dağılır.", None),
    (5.5, ["panel"], "Panel, neyin karşılandığını ve nerede iş kaldığını gösterir.", (1.05, 50, 30)),
    (10, ["soru1", "soru2"], "Bir soru sorarsın. Dağınık maddeler tek yanıtta toplanır, çelişki varsa söylenir.", (1.12, 40, 70)),
    (4.5, ["maddeler"], "Her ekip kendi maddelerini görür.", (1.05, 40, 60)),
    (11, ["kontrol1", "kontrol2"], "Ekip yaptığını yazar. Agent eksiği ve nasıl karşılanacağını söyler.", (1.14, 50, 45)),
    (6.5, ["riskler"], "Risk taraması, çelişen ve net olmayan maddeleri bulur.", (1.08, 40, 40)),
    (5, ["kayitlar"], "Her adım kaydedilir. Kaynaksız yanıt denetimden geçemez.", (1.08, 40, 50)),
    (7, "olcum", f"Aynı 20 soruda kelime araması {o('kelime_aramasi')}, agent {o('daginik')}.", None),
    (4.5, "son", "Son karar her zaman insanda.", None),
]
sahne, js, t = [], [], 0.0
for i, (sure, g, alt, z) in enumerate(S):
    son = i == len(S) - 1
    d = sure if son else sure + .6  # geçiş payı
    if g is None:
        ic = '<div class="kapak"><p class="ust">65 madde, 10 bölüm, tek soru</p><h1>Şartname ne diyordu?</h1><div class="parca">' + "".join(
            f"<span>Madde {m}</span>" for m in ("4.7", "5.5", "5.9", "8.6", "9.2", "7.2", "7.5")) + "</div></div>"
        js.append(f'tl.fromTo("#s{i} h1",{{scale:.94}},{{scale:1,duration:1.4,ease:"power3.out"}},{t}).from("#s{i} .parca span",{{opacity:0,y:40,duration:.5,stagger:.14,ease:"back.out(1.6)"}},{t+1.3});')
    elif g == "olcum":
        cubuk = "".join(f'<div class="s"><span>{a}</span><i class="{c}" style="width:{max(3, 1100*P[k]["dogru"]/P[k]["toplam"]):.0f}px"></i><b>{o(k)}</b></div>' for a, k, c in (
            ("Kelime araması", "kelime_aramasi", "gri"), ("Agent", "daginik", "yesil")))
        kutu = "".join(f"<div><b>{o(k)}</b>{a}</div>" for a, k in (("eksik işi yakaladı", "uyum_eksik"), ("olmayanı uydurmadı", "kapsam_disi"), ("risk ve çelişkiyi buldu", "kusurlar")))
        ic = f'<div class="olc"><h2>İlgili maddelerin tamamı bulundu mu?</h2>{cubuk}<div class="kutu">{kutu}</div></div>'
        js.append(f'tl.from("#s{i} .s i",{{scaleX:0,transformOrigin:"0 50%",duration:1.1,stagger:.35,ease:"power3.out"}},{t+.5}).from("#s{i} .s b",{{opacity:0,duration:.4,stagger:.35}},{t+1.4}).from("#s{i} .kutu div",{{opacity:0,y:30,duration:.5,stagger:.2}},{t+2.4});')
    elif g == "son":
        ic = '<div class="kapak"><h1>Şartname Takip Agent\'ı</h1><p class="ust">github.com/mrv95y/sartname-takip-agenti</p><p class="not">Kurgu şartname, gerçek agent yanıtları</p></div>'
        js.append(f'tl.from("#s{i} h1",{{opacity:0,scale:.94,duration:.8,ease:"power3.out"}},{t+.3}).from("#s{i} p",{{opacity:0,y:20,duration:.5,stagger:.2}},{t+.9});')
    else:
        ic = '<div class="cerceve">' + "".join(f'<img id="g{i}{j}" src="varlik/{a}.png" alt="">' for j, a in enumerate(g)) + "</div>"
        gec = t + 3.2
        if len(g) == 2:
            js.append(f'tl.fromTo("#g{i}1",{{opacity:0}},{{opacity:1,duration:.4}},{gec});')
        else:
            gec = t + .8
        js.append(f'tl.fromTo("#s{i} .cerceve img",{{scale:1,transformOrigin:"{z[1]}% {z[2]}%"}},{{scale:{z[0]},duration:{t+sure-gec-.4:.2f},ease:"sine.inOut"}},{gec+.4:.2f});')
    sahne.append(f'<section id="s{i}" class="clip sahne" style="z-index:{i+1}" data-start="{t:.2f}" data-duration="{d:.2f}" data-track-index="{i%2}">{ic}</section>')
    sahne.append(f'<div id="a{i}" class="clip alt" data-start="{t+.5:.2f}" data-duration="{sure-.6:.2f}" data-track-index="2"><span>{alt}</span></div>')
    js.append(f'tl.from("#a{i} span",{{opacity:0,y:16,duration:.35}},{t+.5:.2f});')
    if i:
        js.append(f'tl.fromTo("#s{i}",{{xPercent:100}},{{xPercent:0,duration:.6,ease:"power3.inOut"}},{t:.2f});')
    t += sure
toplam = round(t, 2)
(K / "sure.txt").write_text(str(toplam))
F = "node_modules/@fontsource-variable/inter/files/inter-{}-wght-normal.woff2"
(K / "index.html").write_text(f'''<!doctype html>
<html lang="tr"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="node_modules/gsap/dist/gsap.min.js"></script>
<style>
@font-face{{font-family:Inter;src:url("{F.format('latin-ext')}");font-weight:100 900;unicode-range:U+0100-02BA,U+1E00-1E9F}}
@font-face{{font-family:Inter;src:url("{F.format('latin')}");font-weight:100 900;unicode-range:U+0000-00FF,U+0131,U+2000-206F}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1920px;height:1080px;overflow:hidden;background:#0c2f2c}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;color:#fff}}
.sahne{{position:absolute;inset:0;background:#0f3b37}}
.cerceve{{position:absolute;left:224px;top:42px;width:1472px;height:828px;border-radius:16px;overflow:hidden;background:#f3f6f5;box-shadow:0 24px 70px #04181699}}
.cerceve img{{position:absolute;inset:0;width:100%;height:100%}}
.alt{{position:absolute;left:0;right:0;bottom:44px;height:120px;display:flex;align-items:center;justify-content:center;z-index:50}}
.alt span{{font-size:38px;font-weight:600;background:#07211fee;border-radius:12px;padding:16px 32px;max-width:1700px;text-align:center}}
.kapak{{position:absolute;inset:0 0 170px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px}}
.kapak h1{{font-size:122px;font-weight:750;letter-spacing:-.03em}}.ust{{font-size:42px;color:#bfe0d8}}.not{{font-size:30px;color:#9cc4bb}}
.parca{{display:flex;gap:18px;margin-top:20px}}.parca span{{font-size:30px;font-weight:600;background:#f3f6f5;color:#134e4a;border-radius:10px;padding:14px 22px}}
.olc{{position:absolute;left:210px;right:210px;top:110px}}.olc h2{{font-size:58px;margin-bottom:50px;letter-spacing:-.02em}}
.s{{display:flex;align-items:center;gap:26px;margin-bottom:30px;font-size:36px}}.s span{{width:280px}}.s i{{height:74px;border-radius:10px}}.s b{{font-size:48px}}.gri{{background:#7f9d97}}.yesil{{background:#5fd39a}}
.kutu{{display:flex;gap:28px;margin-top:60px}}.kutu div{{flex:1;background:#17524c;border-radius:14px;padding:28px 32px;font-size:32px}}.kutu b{{display:block;font-size:66px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{toplam}" data-width="1920" data-height="1080">
{chr(10).join(sahne)}
<audio id="muzik" src="varlik/muzik.wav" data-start="0" data-duration="{toplam}" data-track-index="5" data-volume="0.45"></audio>
</div>
<script>
const tl = gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script></body></html>
''', encoding="utf-8")
print(toplam)
