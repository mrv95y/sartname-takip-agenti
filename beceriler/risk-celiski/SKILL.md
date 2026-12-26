---
name: risk-celiski
description: Şartnamenin bütününde birlikte sağlanamayan maddeleri bulur.
---
Birbirine değinen madde çiftlerini, farklı bölümlerde ve farklı sözcüklerle yazılmış olsalar da bul. Her çift için şunu sor: Ekip birinci maddeye tam olarak, ama yalnızca orada istendiği kadar uyarsa ikinci madde de sağlanır mı?

- Süreleri, oranları ve sıklıkları aynı birime çevirip hesapla.
- Olayların sırasını zaman çizgisine koy.
- İkinci madde sağlanmıyorsa ya da iki madde aynı şey için farklı sınır koyuyorsa bu bir `celiski`dir.

Birbirini tamamlayan maddeleri çelişki sayma. `maddeler` listesine yalnızca çelişen maddeleri koy, gerekçede hesabı ya da sırayı göster, İdareye sorulacak tek bir net soru yaz. Sonucu `riskleri_sun` ile ver.
