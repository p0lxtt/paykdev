from datetime import datetime
from flask_login import UserMixin
from app.extensions import db, login_manager, bcrypt

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_url = db.Column(db.String(255), default=None)
    bio = db.Column(db.Text, default='')
    website = db.Column(db.String(200), default='')
    location = db.Column(db.String(100), default='')
    post_count = db.Column(db.Integer, default=0)
    is_banned = db.Column(db.Boolean, default=False)
    ban_reason = db.Column(db.String(255), default='')
    rank_id = db.Column(db.Integer, db.ForeignKey('ranks.id'), nullable=True)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)

    rank = db.relationship('Rank', backref='users', lazy='joined')
    threads = db.relationship('Thread', back_populates='author', lazy='dynamic', foreign_keys='Thread.user_id')
    posts = db.relationship('Post', back_populates='author', lazy='dynamic', foreign_keys='Post.user_id')

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def update_rank(self):
        from app.models.rank import Rank
        if self.rank and self.rank.is_special:
            return
        eligible = Rank.query.filter(
            Rank.is_special == False,
            Rank.min_posts <= self.post_count
        ).order_by(Rank.min_posts.desc()).first()
        if eligible and self.rank_id != eligible.id:
            self.rank_id = eligible.id
            db.session.commit()

    def is_admin(self):
        return self.rank and self.rank.name in ('Admin', 'Kurucu')

    def get_avatar(self):
        if self.avatar_url:
            return self.avatar_url
        return f"https://api.dicebear.com/7.x/identicon/svg?seed={self.username}"

    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
