# PROGRESS: geliştirme günlüğü

## Plan

- [x] INTENT.md yazıldı ve onaylandı
- [x] Uydurma şartname (65 madde, bilerek eklenmiş 10 kusur) ve doğru yanıtlar
- [x] Arama, agent, hook'lar, hafıza ve kayıtlar
- [x] Arayüz ve tek komutla başlatma
- [x] Testler ve kelime araması ölçümü
- [x] GitHub'a yükleme
- [x] Gerçek modelle ölçüm ve iyileştirme
- [x] 4. turun kalan 10 işi ve risk taraması düzeltmesi
- [x] Yapay zekânın hazırladığı video demo

## 26 Aralık 2026

**Kararlar**
- Konu, proje yöneticisinin gerçek ihtiyacından çıktı: şartnamede dağınık geçen konular kelime aratılarak tek tek okunuyor.
- Başarı hedefi iki kurala indirildi: hiç hata kabul edilmeyen durumlar ve küçük pay bırakılanlar. İlk tablo kullanıcıya karışık gelmişti.
- Model olarak Gemini seçildi: günlük ücretsiz kota var. Her soru birkaç model çağrısı istediği için varsayılan `gemini-3.5-flash-lite`.
- Agent sonucu serbest metin yerine bir araç çağrısıyla sunuyor. Böylece kaynak ve durum kuralları hook'ta kodla denetlenebiliyor.
- Ekip seçimi şifresiz (kapsam dışı). Buna karşılık sunucu varsayılan olarak yalnızca kendi bilgisayarından erişilebilir.
- Yazılımda LangChain gibi bir çatı kullanılmadı; döngü kısa ve okunur kaldı.

**Ne ters gitti**
- Geliştirme ortamından Gemini'ye erişilemedi. Testler gerçek SDK ile sahte bir HTTP sunucusuna karşı çalışıyor; gerçek ölçüm GitHub Actions'a taşındı.
- Risk tarama becerisine yazılan konu listesi, testteki bazı kusurları ele veriyordu. Ölçümden önce genel ifadelerle değiştirildi.
- Telefonda dosya seçme alanı ekrandan taşıyordu, düzeltildi.

**İlk ölçüm:** yalnızca kelime araması 20 dağınık sorunun 4'ünde bütün maddeleri buldu; beklenen 49 maddenin %49'unu yakaladı.

**Gerçek modelle ilk ölçüm** (`degerlendirme/sonuclar-ilk.json`)
- 20 dağınık sorunun 12'si doğru. 3 dağınık soru, 4 uyum örneği ve risk taraması hiç sonuç üretemedi.
- Neden: model kaynağı "Madde 5.6" diye yazıyor, hook ise yalnızca "5.6" kabul ediyordu. Doğru yanıtlar reddediliyor, agent bazen vazgeçip "bulunamadı" diyordu.
- Düzeltme: numara yazımı denetimden önce eşitleniyor. Kaynak kuralı aynen duruyor. Beceri metinleri ve test soruları değişmedi.
- Ölçüm aracı artık sonuç üretemeyen soruyu "tamamlanmadı" değil, yanlış sayıyor.

**İkinci ölçüm** (`degerlendirme/sonuclar-ikinci.json`)
- Dağınık konular 12/20'den 19/20'ye çıktı. Eksik işler 5/5, tam işler 5/5.
- Tutmayan hedefler: risk tarama 3/10, "bulamadım" deme 4/5 (avans sorusunda ödeme maddesinden çıkarım yaptı).
- Karar: risk taraması ikiye bölündü. Maddeler 15'erli gruplarla tek tek inceleniyor, çelişkiler ayrıca bütün şartnamede aranıyor. Bu iş için daha güçlü model kullanılıyor, kotası dolarsa varsayılan modele dönülüyor.
- Karar: aynı kusurlara göre ayar yapma riskine karşı, ayarda kullanılmayan ikinci bir kurgu şartname (6 kusur) kontrol testi olarak eklendi.

**Üçüncü ölçüm** (`degerlendirme/sonuclar-ucuncu.json`)
- Risk tarama 3/10'dan 8/10'a çıktı, ayar yapılmayan ikinci şartnamede 5/6. Dağınık konular bu kez 17/20: model her çalıştırmada birebir aynı yanıtı vermiyor.
- İki soruda agent doğru maddeyi yanıt metninde anmış ama kaynak listesine koymamıştı. Yeni hook kuralı: metinde anılan her madde listede de olmalı.
- "Bulundu" alanının tanımı netleştirildi: yanıt "böyle bir hüküm yok" ise bulundu değildir. Beceriye sonuçları tek tek gözden geçirme adımı eklendi.
- Kayıtlara kullanılan model adı eklendi.

**Dördüncü ölçüm (yarım)**
- Dağınık konular 18/20, "bulamadım" 5/5. Uyum örneklerinin 8'i ve iki risk taraması günlük kota dolduğu için çalışmadı.
- Karar: yarım sonuç tamamlanmış gibi gösterilmiyor; README'de son tam tur esas alındı.

**Video:** HyperFrames ile hazırlandı. Ekranlar gerçek uygulamadan, yanıtlar 3. turun kayıtlarından.

## 27 Aralık 2026

**Dördüncü ölçüm tamamlandı** (`degerlendirme/sonuclar-dorduncu.json`): dağınık 18/20, "bulamadım" 5/5, eksik işler 5/5, tam işler 5/5, risk 8/10, ikinci şartname 5/6. Bütün hedefler tuttu.

**Ne ters gitti:** risk taraması 25 dakika sürdü. Güçlü model yanıt vermediğinde her adımda dört kez bekleniyordu.

| Değişiklik | Risk | İkinci şartname | Süre |
|---|---|---|---|
| Önce | 8/10 | 5/6 | yaklaşık 25 dk |
| Güçlü model bir kez denenir, olmazsa hızlı modelle sürer (`sonuclar-besinci-risk.json`) | 6/10 | 5/6 | 1 dakikadan az |
| Ek olarak risk işlerinde düşünme düzeyi "yüksek" (`sonuclar-altinci-risk.json`) | 8/10 | 6/6 | birkaç dakika |
| Aynı ayarla tekrar (`sonuclar.json`) | 8/10 | 6/6 | birkaç dakika |

- Hızlı modelin varsayılan düşünme düzeyi "minimal". Yalnızca risk işlerinde yükseltildi, çünkü soru yanıtlama zaten hedefte ve hızlı.
- Gemini gün içinde birkaç kez 503 (geçici olarak meşgul) verdi; ölçüm kaldığı yerden sürdürüldü.
- Bir kez test başarısızken kod yüklendi; hemen ardından düzeltildi.
- Açık kalan: hesap gerektiren iki çelişki (5.6-5.7 ve 5.9-8.6) hâlâ yakalanmıyor.
- Video yeni sonuçlarla yeniden üretildi.

**Kullanıcı denemesi (Windows):** kurulum tek komutla çalıştı, ama Gemini anahtarı yanlış yapıştı ve hata ancak soru sorulunca fark edildi. Başlatıcı artık anahtarı baştan denetliyor; geçersizse, daha önce kaydedilmiş olsa bile, yeniden soruyor.
