from app.extensions import db

class Rank(db.Model):
    __tablename__ = 'ranks'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    min_posts = db.Column(db.Integer, default=0)
    color = db.Column(db.String(7), default='#58a6ff')
    badge_icon = db.Column(db.String(50), default='⬡')
    is_special = db.Column(db.Boolean, default=False)  # admin, founder

    @staticmethod
    def seed_ranks():
        ranks_data = [
            {'name': 'Yeni Üye',    'min_posts': 0,   'color': '#8b949e', 'badge_icon': '○', 'is_special': False},
            {'name': 'Üye',         'min_posts': 10,  'color': '#58a6ff', 'badge_icon': '◎', 'is_special': False},
            {'name': 'Aktif Üye',   'min_posts': 50,  'color': '#3fb950', 'badge_icon': '◉', 'is_special': False},
            {'name': 'Süper Üye',   'min_posts': 200, 'color': '#f0883e', 'badge_icon': '⬡', 'is_special': False},
            {'name': 'Elite',       'min_posts': 500, 'color': '#bc8cff', 'badge_icon': '★', 'is_special': False},
            {'name': 'Admin',       'min_posts': 0,   'color': '#ff7b72', 'badge_icon': '⚙', 'is_special': True},
            {'name': 'Kurucu',      'min_posts': 0,   'color': '#ffa657', 'badge_icon': '♛', 'is_special': True},
        ]
        for r in ranks_data:
            if not Rank.query.filter_by(name=r['name']).first():
                db.session.add(Rank(**r))
        db.session.commit()

    def __repr__(self):
        return f'<Rank {self.name}>'
