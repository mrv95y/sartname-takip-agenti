# Vatandaş Hizmetleri Platformu Teknik Şartnamesi (KURGU)

> Bu belge tamamen uydurmadır. Örnekkent Belediyesi diye bir kurum yoktur. Belirsizlik ve çelişkiler ölçüm için bilerek eklenmiştir.

## 1. Genel Hükümler
1.1 İşin konusu, Örnekkent Belediyesi için Vatandaş Hizmetleri Platformunun geliştirilmesi, kurulması ve işletmeye alınmasıdır.
1.2 Platformun geliştirme süresi işe başlama tarihinden itibaren 12 aydır. Bakım süresi bu süreye dâhil değildir.
1.3 Bu şartnamede İdare, Örnekkent Belediyesini; Yüklenici, işi üstlenen firmayı; Platform, teslim edilecek yazılımın tamamını ifade eder.
1.4 Aksi belirtilmedikçe şartnamedeki süreler takvim günüdür.
1.5 Yüklenici, şartname ile ekleri arasında uyuşmazlık görürse 5 iş günü içinde İdareden yazılı açıklama ister.

## 2. Proje Yönetimi
2.1 Yüklenici, işe başlama tarihinden itibaren 15 gün içinde ayrıntılı proje planını İdarenin onayına sunar.
2.2 Yüklenici, her ayın ilk 5 iş günü içinde önceki aya ait ilerleme raporunu İdareye sunar.
2.3 Kilit personel bir proje yöneticisi, iki kıdemli yazılım geliştirici, bir bilgi güvenliği uzmanı ve bir test uzmanından oluşur. İdarenin yazılı oluru olmadan kilit personel değiştirilemez.
2.4 İki haftada bir durum toplantısı yapılır. Tutanak, toplantıdan sonraki 2 iş günü içinde katılımcılara iletilir.
2.5 Yüklenici risk kaydını güncel tutar ve yüksek seviyeli riskleri 1 iş günü içinde İdareye bildirir.
2.6 İşin bir kısmı ancak İdarenin yazılı izniyle alt yükleniciye devredilebilir.

## 3. Yazılım Gereksinimleri
3.1 Platform web tarayıcılarında ve Android ile iOS mobil cihazlarda çalışır.
3.2 Vatandaş, Platform üzerinden başvuru oluşturabilir, belge yükleyebilir ve başvurusunun durumunu izleyebilir.
3.3 Sayfalar yoğun kullanım anlarında da makul sürede açılmalıdır.
3.4 Platform aynı anda en az 5.000 kullanıcıya hizmet verebilmelidir.
3.5 Arayüz WCAG 2.2 AA düzeyine uygun olmalı ve ekran okuyucularla kullanılabilmelidir.
3.6 Arayüz Türkçe ve İngilizce dillerinde sunulur.
3.7 Yüklenici, her sürümün kaynak kodunu sürüm tarihinde İdarenin kod deposuna yükler.
3.8 Arayüz modern ve kullanıcı dostu olmalıdır.
3.9 Başvurunun durumu değiştiğinde vatandaşa SMS ve e-posta gönderilir. SMS gönderimi için bir operatörden hizmet alınır.

## 4. Veri ve Entegrasyon
4.1 Vatandaş girişi merkezi kimlik doğrulama servisi üzerinden yapılır.
4.2 Mevcut sistemdeki yaklaşık 1,2 milyon başvuru kaydı Platforma taşınır.
4.3 Aktarım tamamlandığında kayıt sayılarını ve örneklem kontrollerini içeren bir rapor hazırlanır. Hatalı kayıt oranı binde 1'i geçemez.
4.4 Platform, ilgili diğer kurumların sistemleriyle entegre olmalıdır.
4.5 Platformun servisleri OpenAPI biçiminde belgelenir.
4.6 Kişisel veriler yalnızca işin gerektirdiği ölçüde işlenir. Test ortamlarında gerçek kişisel veri kullanılamaz.
4.7 Kullanıcıların yaptığı işlemlere ait kayıtlar en az 2 yıl saklanır.

## 5. Altyapı ve Güvenlik
5.1 Platform İdarenin veri merkezinde barındırılır. Hiçbir veri yurt dışında tutulamaz.
5.2 Veriler iletim sırasında TLS 1.3, saklanırken AES-256 ile şifrelenir.
5.3 Yönetici hesaplarına çok faktörlü kimlik doğrulama ile girilir.
5.4 Canlıya geçişten önce bağımsız bir kuruluşa sızma testi yaptırılır. Kritik ve yüksek seviyeli bulgular kapatılmadan canlıya geçilemez.
5.5 Kullanıcı erişim ve işlem logları 1 yılın sonunda silinir.
5.6 Veritabanının yedeği günde bir kez alınır. Yedekler farklı bir yerleşkede 90 gün saklanır.
5.7 Felaket durumunda Platform en geç 4 saat içinde yeniden çalışır hâle getirilir ve en fazla 1 saatlik veri kaybı kabul edilir.
5.8 Yüklenici, güvenlik ihlallerini öğrendiği andan itibaren 24 saat içinde İdareye bildirir.
5.9 Platformun aylık çalışır durumda olma oranı en az %99,9 olmalıdır.

## 6. Test ve Kabul
6.1 Test planı, kullanıcı kabul testinden en az 30 gün önce İdareye sunulur.
6.2 Birim testlerinin kod kapsamı en az %80 olmalıdır.
6.3 Yayına almadan önce 5.000 sanal kullanıcıyla yük testi yapılır ve sonuçları İdareye raporlanır.
6.4 Kullanıcı kabul testi en az 20 belediye personelinin katılımıyla 10 iş günü sürer.
6.5 Kullanıcı kabul testi sonunda açık kritik hata kalmamışsa geçici kabul yapılır.
6.6 Kesin kabul, geçici kabulden 6 ay sonra yapılır.
6.7 Kabul sırasında belirlenen eksiklikler Yüklenici tarafından giderilir.

## 7. Eğitim ve Dokümantasyon
7.1 En az 60 belediye personeline 3 gün yüz yüze kullanıcı eğitimi verilir.
7.2 Kullanıcı eğitimleri geçici kabulden önce tamamlanır.
7.3 Yüklenici Türkçe kullanım kılavuzu ile altyazılı ve işaret dili çevirili anlatım videoları hazırlar.
7.4 Eğitim sonunda memnuniyet anketi yapılır. Memnuniyet %80'in altında kalırsa eğitim ücretsiz tekrarlanır.
7.5 Kullanıcı eğitimleri geçici kabulü izleyen 30 gün içinde başlar.
7.6 Sistem yöneticilerine 5 günlük teknik eğitim verilir.

## 8. Bakım ve Destek
8.1 Yüklenici geçici kabulden itibaren 24 ay süreyle ücretsiz bakım ve destek verir.
8.2 Destek masası hafta içi 08.00-18.00 saatlerinde hizmet verir. Kritik hatalar için 7 gün 24 saat ulaşılabilir olur.
8.3 Kritik hata, Platformun tamamen durması ya da veri kaybı yaşanmasıdır. Kritik hatalara 2 saat içinde müdahale edilir ve hata 8 saat içinde çözülür.
8.4 Kritik olmayan hatalara en kısa sürede müdahale edilir.
8.5 Planlı bakım 23.00-06.00 saatleri arasında yapılır ve en az 3 gün önceden duyurulur.
8.6 Bir ay içindeki plansız kesintilerin toplamı 8 saati geçemez.
8.7 Yüklenici, destek taleplerini ve çözüm sürelerini her ay İdareye raporlar.

## 9. Ödeme ve Yaptırımlar
9.1 Teslimi geciken her gün için sözleşme bedelinin binde 5'i Yükleniciden kesilir.
9.2 Madde 5.9'daki oranın altında kalınan her ay için sözleşme bedelinin binde 1'i oranında ceza uygulanır.
9.3 Kesilen cezaların toplamı sözleşme bedelinin %20'sini aşarsa İdare sözleşmeyi feshedebilir.
9.4 Sözleşme bedelinin %30'u proje planının onayında, %50'si geçici kabulde, %20'si kesin kabulde ödenir.

## 10. Teslim ve Gizlilik
10.1 Platformun bütün fikri hakları ve kodları İdareye aittir.
10.2 Yüklenici, iş kapsamında öğrendiği bilgileri sözleşme bittikten sonra da 5 yıl boyunca kimseyle paylaşamaz.
10.3 Sözleşme sonunda bütün yapılandırma bilgileri 30 gün içinde İdareye devredilir ve Yüklenicideki veriler geri döndürülemez biçimde silinir.
10.4 Belgeler elektronik ortamda ve iki basılı nüsha olarak teslim edilir.
10.5 Projede çalışacak herkes işe başlamadan önce gizlilik taahhütnamesi imzalar.
