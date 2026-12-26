# AGENTS.md

Şartname takip uygulaması: FastAPI + SQLite + sade HTML/JS + Gemini agent'ı. Amaç ve başarı ölçütleri `INTENT.md` dosyasındadır; kullanıcı onayı olmadan değiştirme.

## Komutlar

- Çalıştır: `python baslat.py` (`--tarayicisiz`, `--ag`)
- Test: `pip install -r requirements.txt -r requirements-dev.txt && python -m pytest -q`
- Ölç: `python -m degerlendirme.olc` (kaldığı yerden sürer; `--bastan` sıfırlar). GitHub'da: Actions > Olcum.

- Video: `pip install playwright`, `python -m video.ekran_al`, sonra `video/` içinde `npm i`, `python uret.py`, `python muzik.py <süre>`, `npm run render`

## Yapı

- `uygulama/agent.py`: model döngüsü ve araçlar. Yeni görev = `GOREVLER` kaydı + `beceriler/<ad>/SKILL.md` + `kancalar.py` kuralı.
- `uygulama/kancalar.py`: sonuç kullanıcıya gitmeden çalışan kurallar.
- `degerlendirme/sorular.json`: test soruları ve doğru yanıtlar.

## Kurallar

- Depo herkese açık. Gerçek şartname, kurum, kişi verisi ya da API anahtarı ekleme. Gizli bilgi yalnızca `.env` içinde durur.
- Kaynak maddesi olmayan yanıt gösterilmez; hook'ları gevşetme.
- Maddeyi yalnızca insan kapatır.
- Doğru yanıtları puanı yükseltmek için değiştirme; test sorularını beceri dosyalarına yazma. `sonuclar.json` elle düzenlenmez.
- Kullanıcı yazılımcı değil: adımları sade Türkçeyle açıkla, teknik seçimleri sen yap.
- Gün, hafta ya da ay cinsinden tahmin yapma; kapsamı zaman gerekçesiyle küçültme.
- Bir kütüphaneyi kullanmadan önce güncel belgesini oku.
- Her değişiklikte `README.md` ve `PROGRESS.md` dosyalarını güncelle.
