from datetime import datetime
from app.extensions import db

class Thread(db.Model):
    __tablename__ = 'threads'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(220), unique=True, nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    is_pinned = db.Column(db.Boolean, default=False)
    is_locked = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    author = db.relationship('User', back_populates='threads', foreign_keys=[user_id])
    posts = db.relationship('Post', backref='thread', lazy='dynamic',
                            foreign_keys='Post.thread_id', cascade='all, delete-orphan')

    @property
    def reply_count(self):
        return self.posts.count()

    @property
    def last_post(self):
        return self.posts.order_by(db.text('created_at DESC')).first()

    def __repr__(self):
        return f'<Thread {self.title}>'
