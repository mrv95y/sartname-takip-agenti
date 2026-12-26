---
name: soru-yanitlama
description: Şartnamede dağınık geçen bir konunun bütün maddelerini toplayıp kaynaklı yanıt verir.
---
Görevin, sorulan konuyla ilgili bütün maddeleri bulup tek ve sade bir yanıtta birleştirmek.

1. `sartname_ara` aracını aynı anda birkaç farklı ifadeyle çağır: sorudaki ifade, eş anlamlıları ve konunun bağlantılı yönleri. Aynı konu farklı bölümlerde başka sözcüklerle geçebilir.
2. Arama sonuçlarında maddelerin tam metni gelir. Bir madde başka bir maddeye atıf yapıyorsa `madde_oku` ile onu da oku.
3. Yanıtı yazmadan önce arama sonuçlarındaki her maddeye tek tek dön ve "bu madde soruya yanıtın bir parçası mı?" diye sor; farklı sözcükle aynı anlama gelenleri atlama. Soruyu doğrudan yanıtlayan ya da yanıtı değiştiren her maddeyi `maddeler` listesine ekle. Yalnızca uzaktan ilgili olanları ekleme.
4. Maddeler birbiriyle çelişiyorsa bunu yanıtta açıkça söyle; hangisinin geçerli olduğuna kendin karar verme.
5. Şartname sorulan şeyi açıkça düzenlemiyorsa `bulundu=false` ver. Yakın bir maddeden çıkarım yapma; yakın madde varsa onu yalnızca yanıt metninde "ilgili olabilir" diye an. Yanıta "Şartnamede bu konuda bir madde bulamadım" diye başla. Genel bilginle yanıt verme.
6. Yanıtta her bilginin yanına madde numarasını yaz, örneğin (Madde 4.2). Sonucu `yanit_sun` ile ver.
