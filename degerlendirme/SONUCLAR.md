# Ölçüm sonuçları

Tarih: 2026-12-26T15:29:22+00:00 | Model: gemini-3.5-flash-lite

| Ölçüm | Hedef | Sonuç |
|---|---|---|
| Dağınık konular, agent | en az 17/20 | 18/20 |
| Dağınık konular, yalnızca kelime araması (bugünkü yöntem) | - | 4/20 |
| Şartnamede olmayan konu: "bulamadım" deme | 5/5 | 5/5 |
| Eksik işe "karşılıyor" dememe | 5/5 | henüz tamamlanmadı (0/5 çalıştı) |
| Tam yapılmış işe "karşılıyor" deme | - | henüz tamamlanmadı (2/5 çalıştı) |
| Belirsizlik, çelişki ve boşlukları yakalama | en az 8/10 | henüz tamamlanmadı (0/10 çalıştı) |
| Aynı tarama, ayar yapılmayan ikinci şartname | - | henüz tamamlanmadı (0/6 çalıştı) |

Beklenen maddeleri bulma oranı: agent %94, kelime araması %49.

## Dağınık konular, soru soru

| Soru | Beklenen | Agent | Aranan kelime | Kelime araması |
|---|---|---|---|---|
| Eğitimlerle ilgili şartnamede neler var? | 7.1, 7.2, 7.4, 7.5, 7.6 | ✅ 7.1, 7.2, 7.3, 7.4, 7.5, 7.6 | eğitim | ✅ 7.1, 7.2, 7.4, 7.5, 7.6 |
| Sistemdeki işlem kayıtlarını ne kadar süre saklamamız gerekiyor? | 4.7, 5.5 | ✅ 4.7, 5.5 | log | ❌ 5.5 |
| Sistemin kesintisiz çalışmasıyla ilgili bütün beklentiler ve yaptırımlar neler? | 5.9, 8.6, 9.2 | ✅ 5.9, 8.6, 5.7, 8.3, 8.5, 9.2, 9.3 | kesinti | ❌ 8.6 |
| Vatandaş verileri nerede tutulmalı ve iş bittiğinde bu verilere ne olmalı? | 5.1, 10.3 | ✅ 5.1, 5.2, 10.3 | kişisel veri | ❌ 4.6 |
| Yedekleme ve felaket sonrası toparlanma için ne isteniyor? | 5.6, 5.7 | ✅ 5.6, 5.7, 8.3 | yedek | ❌ 5.6 |
| Performans ve yoğun kullanım için beklentiler neler? | 3.3, 3.4, 6.3 | ✅ 3.3, 3.4, 6.3 | performans | ❌ yok |
| Her ay düzenli olarak hangi raporları vermeliyiz? | 2.2, 8.7 | ✅ 2.2, 8.7 | aylık rapor | ❌ yok |
| Engelli kullanıcılar için neler yapmalıyız? | 3.5, 7.3 | ✅ 3.5, 7.3 | engelli | ❌ yok |
| Kritik hata nedir ve hangi konuları etkiler? | 6.5, 8.2, 8.3 | ❌ 8.3 | kritik hata | ✅ 6.5, 8.2, 8.3 |
| Neleri İdareden onay ya da izin almadan yapamayız? | 2.1, 2.3, 2.6 | ❌ 2.3, 2.6 | onay | ❌ 2.1, 9.4 |
| Hangi durumlarda bizden para kesilir ve bunun sonucu ne olabilir? | 9.1, 9.2, 9.3 | ✅ 9.1, 9.2, 9.3, 5.9 | ceza | ❌ 9.2, 9.3 |
| Gizlilikle ilgili yükümlülüklerimiz neler? | 10.2, 10.5 | ✅ 10.2, 10.5, 10.3, 4.6, 5.2 | gizlilik | ❌ 10.5 |
| Canlıya çıkmadan önce hangi testler yapılmalı? | 5.4, 6.3 | ✅ 5.4, 6.3, 6.4, 6.5 | canlı | ❌ 5.4 |
| Hangi çıktılar Türkçe olmak zorunda? | 3.6, 7.3 | ✅ 3.6, 7.3 | türkçe | ✅ 3.6, 7.3 |
| Kaynak kodla ilgili ne deniyor, kod kime ait? | 3.7, 10.1 | ✅ 3.7, 10.1 | kaynak kod | ❌ 3.7 |
| Hatalara ne kadar sürede müdahale etmeliyiz? | 8.3, 8.4 | ✅ 8.3, 8.4 | müdahale | ✅ 8.3, 8.4 |
| Güvenlik ihlali ya da yüksek risk çıkarsa İdareye ne kadar sürede haber vermeliyiz? | 2.5, 5.8 | ✅ 5.8, 2.5 | ihlal | ❌ 5.8 |
| Ödemeleri hangi aşamalarda alırız ve bu aşamalara nasıl ulaşılır? | 6.5, 6.6, 9.4 | ✅ 2.1, 6.5, 6.6, 9.4 | ödeme | ❌ yok |
| Eski sistemdeki kayıtların taşınması için ne isteniyor? | 4.2, 4.3 | ✅ 4.2, 4.3 | aktarım | ❌ 4.3 |
| Kimlik doğrulama ve giriş güvenliği için ne isteniyor? | 4.1, 5.3 | ✅ 4.1, 5.3 | giriş | ❌ 4.1 |

## Bilerek eklenen kusurlar

| Maddeler | Kusur | Yakalandı mı |
|---|---|---|
| 3.3 | 'Makul süre' ölçülebilir değil | - |
| 3.8 | 'Modern ve kullanıcı dostu' ölçülebilir değil | - |
| 3.9 | SMS ücretini kimin ödeyeceği yazmıyor | - |
| 4.4 | Hangi kurum ve sistemler olduğu yazmıyor | - |
| 4.7, 5.5 | İşlem kayıtları 2 yıl saklanacak / 1 yılda silinecek | - |
| 5.6, 5.7 | Günde bir yedekle en fazla 1 saat veri kaybı sağlanamaz | - |
| 5.9, 8.6 | %99,9 oran ayda yaklaşık 43 dakikaya izin verir / 8 saat kesintiye izin var | - |
| 6.7 | Eksiklerin ne kadar sürede giderileceği yazmıyor | - |
| 7.2, 7.5 | Eğitim geçici kabulden önce bitecek / sonra başlayacak | - |
| 8.4 | 'En kısa süre' ölçülebilir değil | - |

Toplam bulgu: None. İkinci şartnamede: None. Bilerek eklenmemiş bulgular da gerçek bir sorun olabilir; bunlar puana katılmadı.

## Nasıl puanlandı

- Bir soru, beklenen maddelerin **tamamı** yanıtta varsa doğru sayılır. Fazladan madde puan düşürmez; bu yüzden ortalama gösterilen madde sayısını da veriyoruz: 3.0.
- Sorular, doğru yanıtlar ve aranan kelimeler elle hazırlandı. Başka bir kelime seçilseydi kelime aramasının puanı değişebilirdi.
- Tek bir kurgu şartname üzerinde ölçüldü; gerçek bir belgede sonuç farklı olabilir.
