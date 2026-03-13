"""
Veritabanını oluşturur, tabloları yaratır, rütbeleri ve admin kullanıcıyı ekler.
Kullanım: python setup_db.py
"""
from app import create_app
from app.extensions import db
from app.models.rank import Rank
from app.models.user import User

app = create_app('development')

with app.app_context():
    print("Tablolar oluşturuluyor...")
    db.create_all()
    print("✓ Tablolar hazır")

    print("Rütbeler ekleniyor...")
    Rank.seed_ranks()
    print("✓ Rütbeler hazır")

    print("Admin kullanıcı kontrol ediliyor...")
    if not User.query.filter_by(username='admin').first():
        founder = Rank.query.filter_by(name='Kurucu').first()
        admin = User(
            username='admin',
            email='admin@paykdev.com',
            rank_id=founder.id if founder else None
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin oluşturuldu  →  kullanıcı: admin  |  şifre: admin123")
    else:
        print("✓ Admin zaten mevcut")

    print("\n=== Kurulum tamamlandı! ===")
    print("Başlatmak için:  python wsgi.py")
    print("Adres:           http://127.0.0.1:5000")
