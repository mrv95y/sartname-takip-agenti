"use strict";
const $ = (s, k = document) => k.querySelector(s), pencere = $("#pencere"), icerik = $("#icerik");
const e = s => String(s ?? "").replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const AD = {acik:"Açık", eksik:"Eksik", belirsiz:"Belirsiz", karsiliyor:"Karşılıyor", onay_bekliyor:"Onay bekliyor", kapandi:"Karşılandı",
  celiski:"Çelişki", bosluk:"Açık nokta", yuksek:"Yüksek", orta:"Orta", dusuk:"Düşük"};
const PY = "Proje Yönetimi";
let D, sayfa = "panel", sohbet = [], filtre = {ekip:null, durum:"", ara:""};
const bellek = {al(k){try{return localStorage.getItem(k)}catch{return null}}, yaz(k,v){try{localStorage.setItem(k,v)}catch{}}};
let ekip = bellek.al("ekip") || PY;
const oturum = Array.from(crypto.getRandomValues(new Uint8Array(12)), b => b.toString(16).padStart(2, "0")).join("");
const rozet = d => `<span class="rozet ${e(d)}">${e(AD[d] || d)}</span>`;
const zaman = z => new Date(z).toLocaleString("tr-TR", {dateStyle:"medium", timeStyle:"short"});

function bildir(m){const b=$("#bildirim");b.textContent=m;b.classList.add("ac");clearTimeout(bildir.t);bildir.t=setTimeout(()=>b.classList.remove("ac"),6000)}
async function api(yol, govde){
  const ayar = govde === undefined ? {} : govde instanceof FormData ? {method:"POST", body:govde} : {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(govde)};
  let r; try { r = await fetch("/api/" + yol, ayar) } catch { throw Error("Sunucuya ulaşılamadı. Uygulama hâlâ açık mı?") }
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Error(typeof j.detail === "string" ? j.detail : "İstek tamamlanamadı. Yazdıklarını kontrol et.");
  return j;
}
async function calis(dugme, yazi, is){
  const eski = dugme.textContent; dugme.disabled = true; dugme.textContent = yazi;
  try { return await is() } catch (h) { bildir(h.message) } finally { dugme.disabled = false; dugme.textContent = eski }
}
async function tazele(){ D = await api("ozet"); $("#belge").textContent = `${D.ad}, ${D.maddeler.length} madde` }
const uyari = () => D.hazir ? "" : `<div class="uyari">Yapay zekâ kapalı: Gemini API anahtarı girilmemiş. Maddelere bakabilirsin, soru sormak ve kontrol için anahtar gerekir.</div>`;
const maddeDugme = m => `<button class="metin" data-madde="${e(m.no)}">Madde ${e(m.no)}</button>`;

const S = {
  panel(){
    const say = d => D.maddeler.filter(m => d.includes(m.durum)).length, n = D.maddeler.length;
    const renk = {kapandi:"#2c8a52", onay_bekliyor:"#4677b8", belirsiz:"#d99a2b", eksik:"#c4483b"};
    const oncelik = D.maddeler.filter(m => ["eksik","belirsiz","onay_bekliyor"].includes(m.durum) && (ekip === PY || m.ekip === ekip));
    return `<div class="bas"><div><h2>Panel</h2><p class="soluk">Şartnamenin ne kadarı karşılandı, nerede iş kaldı?</p></div></div>${uyari()}
    <div class="sayilar"><div class="kart"><b>${say(["kapandi"])}/${n}</b>karşılandı</div><div class="kart"><b>${say(["eksik"])}</b>eksik</div>
    <div class="kart"><b>${say(["belirsiz"])}</b>belirsiz</div><div class="kart"><b>${say(["onay_bekliyor"])}</b>onay bekliyor</div><div class="kart"><b>${say(["acik"])}</b>henüz kontrol edilmedi</div></div>
    <h3>Üstüne gidilecekler</h3><div class="kart tablo">${oncelik.length ? `<table>${oncelik.map(m => `<tr><td>${maddeDugme(m)}</td><td>${e(m.metin)}</td><td>${e(m.ekip)}</td><td>${rozet(m.durum)}</td></tr>`).join("")}</table>` : `<p class="soluk" style="margin:14px 0">Şu anda bekleyen madde yok. Yaptığınız işi kontrol etmek için Maddeler bölümünden bir madde açın.</p>`}</div>
    <h3>Ekiplere göre</h3><div class="kart tablo"><table><tr><th>Ekip</th><th>Durum</th><th>Karşılanan</th></tr>${D.ekipler.map(t => {const l = D.maddeler.filter(m => m.ekip === t); return `<tr><td><button class="metin" data-ekip="${e(t)}">${e(t)}</button></td><td><div class="cubuk" aria-hidden="true">${Object.keys(renk).map(d => `<i style="width:${l.length ? 100*l.filter(m => m.durum === d).length/l.length : 0}%;background:${renk[d]}"></i>`).join("")}</div></td><td>${l.filter(m => m.durum === "kapandi").length}/${l.length}</td></tr>`}).join("")}</table></div>
    ${ekip === PY ? `<h3>Şartname</h3><div class="kart"><p>Numaralı maddeleri olan bir .docx, .pdf, .md ya da .txt yükleyebilirsin. Yeni belge, şimdiki maddelerin ve bütün kayıtların yerine geçer.</p><div class="uyari kucuk">Belge metni Google Gemini'ye gönderilir. Gizli ya da kuruma ait bir şartnameyi yetkili onayı olmadan yükleme.</div><div class="satir"><input type="file" id="dosya" accept=".docx,.pdf,.md,.txt" aria-label="Şartname dosyası"><button data-is="yukle">Yükle ve ekiplere dağıt</button><button class="ikinci" data-is="ornek">Örnek şartnameye dön</button></div></div>` : ""}`;
  },
  sor(){
    const o = ["Eğitimlerle ilgili neler var?", "İşlem kayıtlarını ne kadar saklamalıyız?", "Kesinti olursa ne beklenir, yaptırımı ne?"];
    return `<h2>Soru sor</h2><p class="soluk">Konu farklı bölümlere dağılmış olsa da ilgili maddeleri bir araya getirir.</p>${uyari()}
    <form class="sor" id="soruform"><input id="soru" required minlength="3" maxlength="1000" placeholder="Örneğin: Yedekleme için ne isteniyor?" aria-label="Sorun"><button>Sor</button></form>
    <div class="oneri">${o.map(x => `<button class="ikinci" data-oneri="${e(x)}">${e(x)}</button>`).join("")}</div>
    ${sohbet.map(s => `<article class="kart"><p class="soru">${e(s.soru)}</p><p class="yanit">${e(s.yanit)}</p>${s.maddeler.length ? `<h3>Dayandığı maddeler (${s.maddeler.length})</h3>` : ""}${s.maddeler.map(m => `<div class="kaynak">${maddeDugme(m)} <span class="soluk kucuk">Bölüm: ${e(m.bolum)} · Ekip: ${e(m.ekip)}</span><br>${e(m.metin)}</div>`).join("")}</article>`).join("")}`;
  },
  maddeler(){
    if (filtre.ekip === null) filtre.ekip = ekip;
    return `<h2>Maddeler</h2><p class="soluk">Ekibinin karşılaması gerekenler. Yaptığın işi kontrol etmek için bir madde aç.</p>
    <div class="satir" style="margin-bottom:14px"><select id="fekip" aria-label="Ekibe göre süz"><option value="">Bütün ekipler</option>${D.ekipler.map(t => `<option ${t === filtre.ekip ? "selected" : ""}>${e(t)}</option>`).join("")}</select>
    <select id="fdurum" aria-label="Duruma göre süz"><option value="">Bütün durumlar</option>${["acik","eksik","belirsiz","onay_bekliyor","kapandi"].map(d => `<option value="${d}" ${d === filtre.durum ? "selected" : ""}>${AD[d]}</option>`).join("")}</select>
    <input id="fara" value="${e(filtre.ara)}" placeholder="Metinde geçen kelime" aria-label="Metinde ara"></div><div id="liste"></div>`;
  },
  riskler(){
    return `<div class="bas"><div><h2>Riskler</h2><p class="soluk">Net olmayan, çelişen ya da açıkta kalan noktalar.</p></div>${ekip === PY ? `<button data-is="tara">${D.riskler.length ? "Yeniden tara" : "Şartnameyi tara"}</button>` : ""}</div>${uyari()}
    ${D.riskler.length ? D.riskler.map(r => `<article class="kart"><div class="satir" style="margin-bottom:8px">${rozet(r.tur)}<span class="soluk kucuk">Önem: ${e(AD[r.onem] || r.onem)}</span></div><h3>${e(r.baslik)}</h3><p>${e(r.gerekce)}</p><p><b>İdareye sorulacak:</b> ${e(r.idareye_soru)}</p><div class="satir">${r.maddeler.map(n => maddeDugme({no:n})).join("")}</div></article>`).join("") : `<div class="kart"><p style="margin:0">Henüz tarama yapılmadı.${ekip === PY ? " Taramayı başlattığında bütün maddeler birbiriyle karşılaştırılır." : " Taramayı Proje Yönetimi başlatır."}</p></div>`}`;
  },
  async kayitlar(){
    const l = await api("izler"), g = {"soru-yanitlama":"Soru", "uyum-kontrolu":"Uyum kontrolü", "risk-madde":"Risk taraması", "risk-celiski":"Çelişki taraması", "ekip-atama":"Ekip ataması"};
    return `<h2>Kayıtlar</h2><p class="soluk">Agent her işte hangi aracı kullandı, denetim sonucu kabul etti mi?</p>${l.length ? l.map(i => `<details class="kart"><summary><b>${e(g[i.gorev] || i.gorev)}</b> ${i.basarili ? "" : rozet("eksik")} <span class="soluk kucuk">${zaman(i.zaman)}, ${(i.sure_ms/1000).toLocaleString("tr-TR",{maximumFractionDigits:1})} sn, ${(i.girdi_token+i.cikti_token).toLocaleString("tr-TR")} token</span></summary><p class="kucuk soluk" style="margin-top:12px">${e(i.girdi)}</p>${i.adimlar.map(a => `<div class="adim ${e(a.tur)} ${a.tur === "hook" && a.sonuc !== "kabul" ? "red" : ""}"><b>${a.tur === "hook" ? "Denetim" : a.tur === "arac" ? "Araç" : a.tur === "model" ? "Model" : "Not"}: ${e(a.ad)}</b><br>${a.tur === "hook" ? e(a.sonuc) : `${e(a.girdi?.sorgu || "")} ${a.sonuc ? "→ " + e(a.sonuc.join(", ")) : ""}`}</div>`).join("")}</details>`).join("") : `<div class="kart">Henüz kayıt yok. Bir soru sorduğunda adımları burada görünür.</div>`}`;
  },
  async olcum(){
    const o = await api("olcum"), p = o.puan;
    if (!p) return `<h2>Ölçüm</h2><div class="kart">Henüz ölçüm yapılmadı. Çalıştırmak için: <code>python baslat.py --olc</code></div>`;
    const s = [["Dağınık konunun bütün maddelerini bulma","daginik","en az 17"],["Şartnamede olmayana “bulamadım” deme","kapsam_disi","5"],["Eksik işe “karşılıyor” dememe","uyum_eksik","5"],["Tam işe “karşılıyor” deme","uyum_tam","-"],["Belirsizlik, çelişki ve boşlukları yakalama","kusurlar","en az 8"]];
    return `<h2>Ölçüm</h2><p class="soluk">Doğru yanıtları önceden belli olan kurgu şartname üzerinde. Model: ${e(o.model)}, ${zaman(o.zaman)}</p>
    <div class="sayilar"><div class="kart"><b>${p.daginik.calisan === p.daginik.toplam ? `${p.daginik.dogru}/20` : "-"}</b>dağınık konu, agent</div><div class="kart"><b>${p.kelime_aramasi.dogru}/20</b>aynı sorular, yalnızca kelime araması</div></div>
    <div class="kart tablo"><table><tr><th>Ölçüm</th><th>Hedef</th><th>Sonuç</th></tr>${s.map(([a,k,h]) => `<tr><td>${a}</td><td>${h}</td><td><b>${p[k].calisan === p[k].toplam ? `${p[k].dogru}/${p[k].toplam}` : "tamamlanmadı"}</b></td></tr>`).join("")}</table></div>`;
  }
};
function liste(){
  const l = D.maddeler.filter(m => (!filtre.ekip || m.ekip === filtre.ekip) && (!filtre.durum || m.durum === filtre.durum) && m.metin.toLocaleLowerCase("tr").includes(filtre.ara.toLocaleLowerCase("tr")));
  $("#liste").innerHTML = `<div class="kart tablo">${l.length ? `<table><tr><th>Madde</th><th>Beklenti</th><th>Ekip</th><th>Durum</th></tr>${l.map(m => `<tr><td>${maddeDugme(m)}</td><td>${e(m.metin)}</td><td>${e(m.ekip)}</td><td>${rozet(m.durum)}</td></tr>`).join("")}</table>` : `<p class="soluk" style="margin:14px 0">Bu süzmeye uyan madde yok.</p>`}</div>`;
}
async function ciz(s = sayfa){
  sayfa = s;
  document.querySelectorAll("nav button").forEach(b => b.dataset.s === s ? b.setAttribute("aria-current","page") : b.removeAttribute("aria-current"));
  try { const h = await S[s](); if (sayfa !== s) return; icerik.innerHTML = h; if (s === "maddeler") liste() } catch (h) { bildir(h.message) }
}
const sonucHtml = s => `${rozet(s.durum)}<p style="margin-top:8px">${e(s.gerekce)}</p>${s.eksikler.length ? `<b>Eksik olan</b><ul>${s.eksikler.map(x => `<li>${e(x)}</li>`).join("")}</ul>` : ""}${s.oneriler.length ? `<b>Nasıl karşılanır</b><ul>${s.oneriler.map(x => `<li>${e(x)}</li>`).join("")}</ul>` : ""}${s.idareye_soru ? `<p><b>İdareye sorulacak:</b> ${e(s.idareye_soru)}</p>` : ""}`;
async function maddeAc(no){
  let m; try { m = await api("madde/" + encodeURIComponent(no)) } catch (h) { return bildir(h.message) }
  const benim = ekip === m.ekip || ekip === PY, son = m.kontroller[0], y = ekip === PY;
  pencere.innerHTML = `<div><div class="bas" style="margin:0"><div><h2>Madde ${e(m.no)}</h2><span class="soluk">Bölüm: ${e(m.bolum)} · Ekip: ${e(m.ekip)}</span> ${rozet(m.durum)}</div><button class="ikinci" data-kapat>Kapat</button></div>
  <div class="madde">${e(m.metin)}</div>
  ${son ? `<h3>Son kontrol</h3><p class="soluk kucuk">${zaman(son.zaman)}, ${e(son.ekip)}: “${e(son.yapilan)}”</p>${sonucHtml(son.sonuc)}` : ""}
  ${y && m.durum === "onay_bekliyor" ? `<div class="kart"><p>Agent bu maddeyi karşılanmış görüyor. Son karar senin.</p><button data-m="kapat">Karşılandı olarak kapat</button></div>` : ""}
  ${y && m.durum === "kapandi" ? `<p><button class="ikinci" data-m="ac">Yeniden aç</button></p>` : ""}
  ${benim && m.durum !== "kapandi" ? `<h3><label for="yapilan">Bu madde için ne yaptınız?</label></h3><textarea id="yapilan" maxlength="4000" placeholder="Sayı, süre ve yöntemi de yazın."></textarea><p style="margin-top:10px"><button data-m="kontrol">Şartnameyle karşılaştır</button></p>` : ""}
  ${m.kararlar.length ? `<h3>Kayıtlı kararlar</h3><ul>${m.kararlar.map(k => `<li>${e(k.metin)} <span class="soluk kucuk">${zaman(k.zaman)}</span></li>`).join("")}</ul>` : ""}
  ${y ? `<h3><label for="karar">Netleşen karar ekle</label></h3><p class="soluk kucuk">İdarenin açıklamasını yaz. Agent bundan sonraki yanıtlarında bunu da dikkate alır.</p><textarea id="karar" maxlength="1000" style="min-height:64px"></textarea><p style="margin-top:10px"><button class="ikinci" data-m="karar">Kararı kaydet</button></p>` : ""}</div>`;
  pencere.dataset.no = no; if (!pencere.open) pencere.showModal(); pencere.scrollTop = 0;
}
document.addEventListener("click", async ev => {
  if (ev.target === pencere) return pencere.close();
  const b = ev.target.closest("button"); if (!b) return; const d = b.dataset;
  if (d.s) return ciz(d.s);
  if (d.madde) return maddeAc(d.madde);
  if (d.ekip) { filtre = {ekip:d.ekip, durum:"", ara:""}; return ciz("maddeler") }
  if (d.oneri) { $("#soru").value = d.oneri; return $("#soruform").requestSubmit() }
  if ("kapat" in d) return pencere.close();
  if (d.is === "tara") return calis(b, "Taranıyor...", async () => { await api("riskler", {ekip}); await tazele(); ciz() });
  if (d.is === "ornek") { if (confirm("Şimdiki maddeler ve bütün kayıtlar silinip örnek şartname yüklenecek. Devam edilsin mi?")) calis(b, "Yükleniyor...", async () => { await api("ornek", {ekip}); sohbet = []; await tazele(); ciz() }); return }
  if (d.is === "yukle") {
    const f = $("#dosya").files[0]; if (!f) return bildir("Önce bir dosya seç.");
    if (!confirm("Şimdiki maddeler ve bütün kayıtlar silinip bu belge yüklenecek. Metin Google Gemini'ye gönderilecek. Devam edilsin mi?")) return;
    const g = new FormData(); g.append("dosya", f);
    return calis(b, "Maddeler dağıtılıyor...", async () => { const r = await api("yukle?ekip=" + encodeURIComponent(ekip), g); sohbet = []; await tazele(); await ciz(); bildir(`${r.madde_sayisi} madde yüklendi.`) });
  }
  if (d.m) {
    const no = pencere.dataset.no, alan = {kontrol:"yapilan", karar:"karar"}[d.m], v = alan && $("#" + alan).value.trim();
    if (alan && v.length < 5) return bildir("Önce birkaç kelimeyle yaz.");
    return calis(b, d.m === "kontrol" ? "Karşılaştırılıyor..." : "Kaydediliyor...", async () => {
      await api(`madde/${encodeURIComponent(no)}/${d.m}`, {ekip, ...(alan === "yapilan" ? {yapilan:v} : alan ? {metin:v} : {})});
      await tazele(); await ciz(); await maddeAc(no);
    });
  }
});
document.addEventListener("submit", ev => {
  if (ev.target.id !== "soruform") return; ev.preventDefault();
  const soru = $("#soru").value.trim();
  calis($("#soruform button"), "Maddelere bakılıyor...", async () => { const y = await api("sor", {soru, oturum}); sohbet.unshift({...y, soru}); if (sayfa === "sor") ciz() });
});
document.addEventListener("change", ev => {
  const t = ev.target;
  if (t.id === "ekip") { ekip = t.value; bellek.yaz("ekip", ekip); filtre.ekip = null; ciz() }
  if (t.id === "fekip") { filtre.ekip = t.value; liste() }
  if (t.id === "fdurum") { filtre.durum = t.value; liste() }
});
document.addEventListener("input", ev => { if (ev.target.id === "fara") { filtre.ara = ev.target.value; liste() } });
(async () => {
  try { await tazele(); if (!D.ekipler.includes(ekip)) ekip = PY; $("#ekip").innerHTML = D.ekipler.map(t => `<option ${t === ekip ? "selected" : ""}>${e(t)}</option>`).join(""); await ciz() } catch (h) { bildir(h.message) }
})();
