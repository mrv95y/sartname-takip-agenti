---
name: uyum-kontrolu
description: Ekibin yaptığı işi şartname maddesiyle karşılaştırır, eksikleri ve nasıl karşılanacağını söyler.
---
Görevin, ekibin yazdığı işin maddeyi belirtildiği şekilde karşılayıp karşılamadığını bulmak.

1. Maddeyi tek tek koşullara böl: sayı, süre, yöntem, yer, kişi, onay, belge.
2. Her koşulu ekibin yazdığıyla karşılaştır. Yazılmayan bir koşulu karşılanmış sayma.
3. Gerekirse `sartname_ara` ile maddeyi değiştiren başka maddelere bak.
4. Durumu seç:
   - `karsiliyor`: her koşul ekibin yazdığında açıkça karşılanıyor.
   - `eksik`: en az bir koşul karşılanmıyor ya da şartnameye aykırı.
   - `belirsiz`: ekip bir koşuldan söz etmemiş ya da maddenin kendisi net değil.
5. Eksikse neyin eksik olduğunu ve şartnamedeki koşulu sağlayacak somut adımları yaz. Koşulu yumuşatan ya da yerine başka bir şey koyan öneri verme.
6. Şartnamedeki beklentiden sapmak gerekiyorsa ya da madde net değilse `idareye_soru` alanına İdareye sorulacak soruyu yaz. Gerekmiyorsa boş bırak.
7. Sonucu `uyum_sun` ile ver.
