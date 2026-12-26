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

(Mac'te `python3 baslat.py`, Windows'ta gerekirse `py baslat.py`.) Komut gerekenleri kurar, ilk seferde [Gemini API anahtarını](https://aistudio.google.com/apikey) sorar, `.env` dosyasına yazar ve tarayıcıyı açar. `.env` GitHub'a gitmez. Anahtar girilmezse maddeler ve panel açılır, yapay zekâ özellikleri kapalı kalır.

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
| Control | Evaluation: 45 örnekli puanlı test | `degerlendirme/` |

## Ölçülen sonuç

<!-- OLCUM -->
Aynı 20 dağınık soruda **yalnızca kelime araması 4/20** soruda bütün ilgili maddeleri buldu. Agent'ın gerçek ölçümü henüz çalıştırılmadı.
<!-- /OLCUM -->

Yöntem: [`degerlendirme/sorular.json`](degerlendirme/sorular.json) içinde 20 dağınık konu, 5 şartnamede olmayan konu, 10 uyum örneği ve 10 bilerek eklenmiş kusur vardır. Puanlamayı kod yapar.

## Video demo

Henüz eklenmedi.

## Sınırlar

- Şifreli giriş yoktur, ekip listeden seçilir. `--ag` yalnızca güvenilen bir ağda kullanılmalıdır.
- Yüklenen belge metni Google Gemini'ye gönderilir. Gizli bir şartname yetkili onayı olmadan yüklenmemelidir.
- Yanıtlar hukuki görüş değildir.
