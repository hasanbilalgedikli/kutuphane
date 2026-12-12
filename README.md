# 📚 Kütüphane Yönetim Sistemi (Library Management System)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

Modern web teknolojileri kullanılarak geliştirilmiş; kitap envanteri, üye kaydı, ödünç/iade süreçleri ve otomatik gecikme cezası takibi sunan kapsamlı bir **Kütüphane Yönetim Sistemidir**.

---

## ✨ Temel Özellikler

- 🔐 **Yönetici Kimlik Doğrulama:** Session tabanlı güvenli giriş/çıkış altyapısı.
- 📊 **Canlı Gösterge Paneli (Dashboard):** Toplam kitap çeşidi, raftaki stok, ödünçteki eserler ve kayıtlı üye metriklerinin anlık takibi.
- 📖 **Katalog & Üye Yönetimi (CRUD):** Kitap ekleme, modal pencere ile hızlı güncelleme, silme, üye kaydı ve çoklu kriterli anlık arama.
- ⏳ **Akıllı Ödünç & İade Otomasyonu:** Otomatik stok düşümü, özelleştirilebilir ödünç süresi ve son teslim tarihini aşan kitaplar için günlük ceza hesaplama.
- 📥 **Excel / CSV Raporlama:** Kütüphane envanterini Türkçe karakter uyumlu (UTF-8 BOM) CSV formatında tek tıkla dışa aktarma.
- 🕒 **İşlem Geçmişi (Audit Log):** İade edilen tüm kitapların geçmiş kayıtlarını listeleme.

---

## 📂 Proje Mimarisi

```text
kutuphane/
├── app.py               # Ana Flask uygulaması, rotalar ve iş mantığı
├── requirements.txt     # Proje bağımlılıkları
├── README.md            # Proje dokümantasyonu
├── LICENSE              # MIT Açık Kaynak Lisansı
├── .gitignore           # Git tarafından yoksayılacak dosyalar
└── templates/
    ├── index.html       # Yönetim paneli ve dashboard arayüzü
    └── login.html       # Yönetici giriş ekranı