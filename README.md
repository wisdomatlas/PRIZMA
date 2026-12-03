# Prizma v0.3
Dokuz ayrı PDF'yi proje köküne koyun. Birleşik 7-8 baskısı kullanılmaz.
PowerShell:
```
py -m pip install -r requirements.txt
py scripts/import_prizma.py
```
Çıktılar: database/prizma.sqlite, reports/import-report.json, public/covers/.
Ham metin korunur. Yazı sınırları PDF yer imlerine göre sayfa bazlıdır; dipnotlar, satır sonu tireleri ve alt başlıklar sonraki aşamada ayrıntılı kontrol gerektirir. Cilt 9 basılı sayfa numarası bilinmediğinden NULL bırakılır. Kaynak PDF ve üretilen içerik git dışında tutulur; yayın izni doğrulanmadan yayımlamayın.

## v1.0
Mevcut veritabanı ile çalışır. npm install, npm run build, npm run check. Soru çıkarımı ilk soru ile sınırlıdır; reports/question-review.json kontrol içindir. Dipnotlar otomatik silinmez. Yayın izni olmadan deploy etmeyin.
