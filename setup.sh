#!/bin/bash
# PAYKDEV Se
set -e

echo "=== PAYKDEV Kurulum Scripti ==="

# 1. Virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Bağımlılıklar
pip install -r requirements.txt

# 3. .env dosyası
if [ ! -f .env ]; then
    cp .env.example .env
    echo ">>> .env oluşturuldu. Lütfen düzenleyin!"
fi

# 4. Veritabanı migration
flask db init 2>/dev/null || true
flask db migrate -m "Initial migration"
flask db upgrade

# 5. Rank seed
python3 -c "
from app import create_app
from app.extensions import db
from app.models.rank import Rank
app = create_app('development')
with app.app_context():
    Rank.seed_ranks()
    print('Rütbeler oluşturuldu.')
"

# 6. Admin kullanıcı oluştur
python3 -c "
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.rank import Rank
app = create_app('development')
with app.app_context():
    if not User.query.filter_by(username='admin').first():
        admin_rank = Rank.query.filter_by(name='Kurucu').first()
        user = User(username='admin', email='admin@paykdev.com', rank_id=admin_rank.id if admin_rank else None)
        user.set_password('admin123')
        db.session.add(user)
        db.session.commit()
        print('Admin kullanıcı oluşturuldu: admin / admin123')
    else:
        print('Admin zaten var.')
"

echo "=== Kurulum tamamlandı! ==="
echo "Başlatmak için: flask run  veya  gunicorn -w 4 wsgi:app"
