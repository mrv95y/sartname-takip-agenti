# Şartname Takip Agent'ı

Büyük bir projede ekiplerin şartnamedeki beklentileri bulmasına, yaptıkları işi maddelerle karşılaştırmasına ve karşılanmayan maddelerin üstüne gitmesine yardım eden bir yapay zekâ uygulaması. Neden yapıldığı: [INTENT.md](INTENT.md).

> Bu depodaki şartname, belediye ve veriler tamamen **uydurmadır**.

## Ne yapar

- **Soru sor:** Farklı bölümlere dağılmış bir konunun maddelerini tek yanıtta toplar, madde numaralarını gösterir. Konu şartnamede yoksa "bulamadım" der.
- **Maddeler:** Her ekip kendi maddelerini görür, yaptığını yazar. Agent "karşılıyor", "eksik" ya da "belirsiz" der; eksikse nasıl karşılanacağını yazar.
- **Riskler:** Belirsiz, çelişen ve açıkta kalan maddeleri, İdareye sorulacak soruyla birlikte listeler.
- **Panel:** Kaç maddenin karşılandığını ve bekleyen işleri gösterir. Bir maddeyi yalnızca Proje Yönetimi kapatabilir.
- **Kayıtlar ve Ölçüm:** Agent'ın her adımını ve test puanlarını gösterir.

## Nasıl çalıştırılır

[Python 3.11+](https://www.python.org/downloads/) gerekir. Proje klasöründe tek komut:

```
python baslat.py
```

(Mac'te `python3 baslat.py`, Windows'ta gerekirse `py baslat.py`.) Komut gerekenleri kurar, ilk seferde [Gemini API anahtarını](https://aistudio.google.com/apikey) sorar, geçerli olduğunu kontrol eder, `.env` dosyasına yazar ve tarayıcıyı açar. Anahtar geçersizse yeniden sorar. `.env` GitHub'a gitmez. Anahtar girilmezse maddeler ve panel açılır, yapay zekâ özellikleri kapalı kalır.

- Aynı ağdaki ekip arkadaşlarına açmak için: `python baslat.py --ag`
- Testleri puanlamak için: `python baslat.py --olc`

## Parçalar

| Parça | Dosya |
|---|---|
| Kullanıcı arayüzü | `uygulama/statik/` |
| Yapay zekâ agent'ı | `uygulama/agent.py` |
| Arama (RAG) | `uygulama/arama.py` |
| Veri ve hafıza (SQLite) | `uygulama/depo.py` |
| Denetim ve ölçüm | `uygulama/kancalar.py`, `degerlendirme/` |

## Kullanılan kurs konuları

| Alan | Konu | Nerede |
|---|---|---|
| Context | System prompt | `uygulama/agent.py`, `SISTEM` |
| Context | RAG, hybrid search (kelime + embedding) | `uygulama/arama.py` |
| Context | Hafıza: önceki sorular ve yöneticinin kaydettiği kararlar | `uygulama/depo.py`, `Agent.sor`, `Agent._goster` |
| Context | Context engineering: yalnızca göreve ait beceri ve ilgili maddeler modele gider | `Agent.calistir` |
| Action | Agent ve tool'lar (`sartname_ara`, `madde_oku`) | `uygulama/agent.py` |
| Action | Skill'ler: her görevin çalışma yöntemi | `beceriler/*/SKILL.md` |
| Control | Hook: kaynağı uydurma ya da kendiyle çelişen sonuç kodla reddedilir, agent düzeltir | `uygulama/kancalar.py` |
| Control | Human in the loop: maddeyi yönetici kapatır | `uygulama/sunucu.py`, `kapat` |
| Control | Observability: adım, süre ve token kaydı | Kayıtlar ekranı, `iz` tablosu |
| Control | Evaluation: 45 örnekli puanlı test ve 6 kusurlu kontrol şartnamesi | `degerlendirme/` |

## Ölçülen sonuç

<!-- OLCUM -->
| Ölçüm | Hedef | İlk tur | Son sonuç |
|---|---|---|---|
| Dağınık konuda ilgili maddelerin tamamını bulma | en az 17/20 | 12/20 | **18/20** |
| Aynı sorular, yalnızca kelime araması (önceki yöntem) | - | 4/20 | 4/20 |
| Şartnamede olmayana "bulamadım" deme | 5/5 | 5/5 | **5/5** |
| Eksik işe "karşılıyor" dememe | 5/5 | yarım kaldı | **5/5** |
| Tam işe "karşılıyor" deme | - | yarım kaldı | 5/5 |
| Belirsizlik, çelişki ve boşlukları yakalama | en az 8/10 | sonuç yok | **8/10** |
| Aynı tarama, ayar yapılmayan ikinci şartname | - | - | 6/6 |

Soru soru sonuçlar: [`degerlendirme/SONUCLAR.md`](degerlendirme/SONUCLAR.md). Ara turlar ve neyin neden değiştiği: [PROGRESS.md](PROGRESS.md).

Sonuçları okurken:
- İlk dört satır 26-27 Aralık'taki 4. turdan, risk satırları 27 Aralık'taki son risk ölçümünden gelir. Arada yalnızca risk taraması değişti.
- Model her çalıştırmada birebir aynı yanıtı vermez. Tam turlarda dağınık konu puanı 17 ile 19 arasında oynadı.
- İyileştirmeler aynı örneklere bakılarak yapıldı; ikinci şartname bu yüzden eklendi.
- Risk taraması hesap gerektiren iki çelişkiyi son ölçümlerin hiçbirinde bulamadı: günlük yedek ile 1 saatlik veri kaybı sınırı (5.6, 5.7) ve %99,9 çalışma oranı ile 8 saatlik kesinti sınırı (5.9, 8.6).
<!-- /OLCUM -->

Yöntem: [`degerlendirme/sorular.json`](degerlendirme/sorular.json) içinde 20 dağınık konu, 5 şartnamede olmayan konu, 10 uyum örneği ve 10 bilerek eklenmiş kusur vardır. İkinci, ayrı bir kurgu şartnamede 6 kusur daha bulunur. Puanlamayı kod yapar.

## Video demo

[video/demo.mp4](video/demo.mp4) (yaklaşık 1 dakika, müzikli ve altyazılı). Yapay zekâ agent'ı tarafından [HyperFrames](https://github.com/heygen-com/hyperframes) ile hazırlandı. Ekranlardaki yanıtlar, ölçümde agent'ın verdiği gerçek yanıtlardır; videoda yeniden oynatılır. Müzik kodla üretildi (`video/muzik.py`).

## Sınırlar

- Şifreli giriş yoktur, ekip listeden seçilir. `--ag` yalnızca güvenilen bir ağda kullanılmalıdır.
- Yüklenen belge metni Google Gemini'ye gönderilir. Gizli bir şartname yetkili onayı olmadan yüklenmemelidir.
- Yanıtlar hukuki görüş değildir.
