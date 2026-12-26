# PROGRESS: geliştirme günlüğü

## Plan

- [x] INTENT.md yazıldı ve onaylandı
- [x] Uydurma şartname (65 madde, bilerek eklenmiş 10 kusur) ve doğru yanıtlar
- [x] Arama, agent, hook'lar, hafıza ve kayıtlar
- [x] Arayüz ve tek komutla başlatma
- [x] Testler ve kelime araması ölçümü
- [ ] GitHub'a yükleme
- [ ] Gerçek modelle ölçüm, gerekirse iyileştirme (önce ve sonra)
- [ ] Yapay zekânın hazırladığı video demo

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
