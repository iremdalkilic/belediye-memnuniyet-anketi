# Kozan Belediyesi Memnuniyet Anketi

Kozan Belediyesi’ndeki stajım sırasında geliştirdiğim web tabanlı bir anket uygulaması. 
Vatandaşların ve belediye personelinin belediye hizmetleri hakkındaki görüşlerini toplamayı ve analiz etmeyi amaçlıyor. 
Proje şu anda PythonAnywhere üzerinde canlı olarak çalışıyor.

## Canlı Demo

Sitenin çalışan haline buradan ulaşabilirsiniz:  
https://iremdalkilic.pythonanywhere.com

## Projede Neler Yaptım?

- Hem vatandaşlar hem de belediye personeli için ayrı anket akışları oluşturdum.
- Katılımcılardan cinsiyet, yaş grubu ve mahalle bilgilerini alarak demografik analiz yapmayı sağladım.
- Soruları veritabanından dinamik olarak çekecek şekilde düzenledim.
- 1’den 5’e kadar puanlama sistemi ile anket formu hazırladım.
- Yönetici paneli yaptım. Admin girişinden (şifre: kozan123) sonra anket sonuçlarını grafiklerle görebiliyorum.
- PythonAnywhere’de sorunsuz çalışması için SQLite veritabanına taşıdım.

## Kullandığım Teknolojiler

- Backend: Python + Flask
- Veritabanı: SQLite
- Frontend: HTML, CSS, JavaScript, Chart.js
- Hosting: PythonAnywhere

## Klasör Yapısı

```text
├── app.py                  # Projenin ana Python kodu, tüm yönlendirmeler ve veritabanı işlemleri burada dönüyor.
├── templates/              # Sitenin tüm arayüz tasarımlarının durduğu klasör.
│   ├── index.html          # Vatandaş ve personel giriş butonlarının olduğu ilk karşılama sayfası.
│   ├── demografi.html      # Ankete başlamadan önce yaş, cinsiyet ve mahalle bilgilerinin alındığı form.
│   ├── anket.html          # Veritabanından gelen soruların listelendiği ve puanlandığı anket sayfası.
│   ├── tesekkur.html       # Anket başarıyla gönderildiğinde katılımcının karşısına çıkan onay ekranı.
│   ├── admin_giris.html    # Yönetici panelinin şifre korumalı giriş sayfası.
│   └── admin_panel.html    # Gelen oyların grafiklerle ve tablolarla listelendiği raporlama ekranı.
└── belediye_anket.db       # Sistemde kullanılan oyların ve anket sorularının tutulduğu SQLite veritabanı dosyası.
```

## Lisans
Bu proje staj çalışması olarak geliştirilmiştir. Tüm hakları saklıdır.

---
İrem Dalkılıç
