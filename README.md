# 📚 Kütüphane Yönetim Sistemi (Library Management System)

Python (Flask) ve SQLite kullanılarak geliştirilmiş, yönetici girişli ve otomatik ceza hesaplamalı web tabanlı kütüphane otomasyon sistemidir.

## 🚀 Özellikler
- **Yönetici Kimlik Doğrulama:** Session tabanlı güvenli giriş/çıkış sistemi (`admin` / `1234`).
- **Gösterge Paneli (Dashboard):** Kitap çeşidi, toplam stok, ödünçteki kitap ve üye sayılarının anlık takibi.
- **Kitap ve Üye Yönetimi (CRUD):** Kitap ekleme, düzenleme, silme, üye kaydı ve çoklu kriterli anlık arama.
- **Ödünç & İade Otomasyonu:** Otomatik stok düşümü, son teslim tarihi belirleme ve geciken kitaplar için günlük ceza hesaplama.
- **Raporlama:** Tek tıkla Excel uyumlu CSV envanter raporu dışa aktarma.

## 🛠️ Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python app.py