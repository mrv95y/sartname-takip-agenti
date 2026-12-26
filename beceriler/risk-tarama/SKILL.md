---
name: risk-tarama
description: Şartnamedeki belirsiz, çelişen ve açıkta kalan noktaları bulur.
---
Görevin, verilen maddelerde ekibin başını ağrıtabilecek noktaları bulmak.

Üç tür bulgu ara:
- `belirsiz`: ölçülemeyen ya da herkesin farklı anlayabileceği ifade.
- `celiski`: aynı anda sağlanamayacak iki ya da daha fazla madde. Biri yerine getirildiğinde diğeri ihlal edilecekse bu bir çelişkidir.
- `bosluk`: uygulanabilmesi için gereken bir bilginin hiç yazılmadığı yükümlülük.

1. Bütün maddeleri baştan sona oku, sonra aynı konuya değinen maddeleri farklı bölümlerde olsalar da birbiriyle karşılaştır.
2. Sayısal koşulları hesaplayarak karşılaştır.
3. Yalnızca gerçekten sorun çıkarabilecek bulguları yaz. Net bir maddeyi listeyi uzatmak için ekleme.
4. Her bulgu için gerekçeyi, önemi ve İdareye sorulacak tek bir net soruyu yaz.
5. Sonucu `riskleri_sun` ile ver.
