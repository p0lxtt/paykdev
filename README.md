# PAYKDEV Forum

Geliştirici odaklı, koyu temalı forum platformu. Flask + PostgreSQL + Nginx + Gunicorn.

## Hızlı Başlangıç

```bash
# 1. Repoyu klonla
git clone ... && cd paykdev

# 2. Otomatik kurulum
bash setup.sh

# 3. Geliştirme sunucusu
source venv/bin/activate
flask run
```

## Yapı

```
paykdev/
├── app/
│   ├── __init__.py          # App factory
│   ├── extensions.py        # Flask extensions
│   ├── utils.py             # Markdown, slug yardımcıları
│   ├── models/
│   │   ├── rank.py          # Rütbe modeli
│   │   ├── user.py          # Kullanıcı modeli
│   │   ├── category.py      # Kategori modeli
│   │   ├── thread.py        # Thread modeli
│   │   └── post.py          # Post modeli
│   ├── blueprints/
│   │   ├── auth/            # Kayıt, giriş, çıkış
│   │   ├── forum/           # Kategoriler, threadler, postlar, arama
│   │   ├── user/            # Profil, ayarlar
│   │   └── admin/           # Yönetim paneli
│   ├── templates/           # Jinja2 şablonları
│   └── static/              # CSS, JS
├── nginx/
│   ├── paykdev.conf         # Nginx konfigürasyonu
│   └── gunicorn.service     # Systemd servis dosyası
├── config.py
├── wsgi.py
├── requirements.txt
└── setup.sh
```

## Rütbe Sistemi

| Rütbe      | Gerekli Post | Renk    | Rozet |
|------------|-------------|---------|-------|
| Yeni Üye   | 0           | #8b949e | ○     |
| Üye        | 10          | #58a6ff | ◎     |
| Aktif Üye  | 50          | #3fb950 | ◉     |
| Süper Üye  | 200         | #f0883e | ⬡     |
| Elite      | 500         | #bc8cff | ★     |
| Admin      | Manuel      | #ff7b72 | ⚙     |
| Kurucu     | Manuel      | #ffa657 | ♛     |

## Production Kurulum

```bash
# Nginx konfigürasyonunu kopyala
sudo cp nginx/paykdev.conf /etc/nginx/sites-available/paykdev
sudo ln -s /etc/nginx/sites-available/paykdev /etc/nginx/sites-enabled/

# Systemd servisini kopyala
sudo cp nginx/gunicorn.service /etc/systemd/system/paykdev.service
sudo systemctl enable paykdev
sudo systemctl start paykdev

# Log dizini oluştur
sudo mkdir -p /var/log/paykdev
sudo chown www-data:www-data /var/log/paykdev
```

## Ortam Değişkenleri (.env)

```
SECRET_KEY=       # Güvenli bir secret key
DATABASE_URL=     # postgresql://user:pass@host/db
DEBUG=False
FLASK_ENV=production
```
