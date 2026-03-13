from datetime import datetime
from app.extensions import db

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, default='')
    icon = db.Column(db.String(50), default='📁')
    color = db.Column(db.String(7), default='#58a6ff')
    order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    threads = db.relationship('Thread', backref='category', lazy='dynamic',
                              cascade='all, delete-orphan')

    @property
    def thread_count(self):
        return self.threads.count()

    @property
    def post_count(self):
        from app.models.post import Post
        from app.models.thread import Thread
        return db.session.query(Post).join(Thread).filter(
            Thread.category_id == self.id
        ).count()

    @property
    def last_thread(self):
        from app.models.thread import Thread
        return self.threads.order_by(Thread.updated_at.desc()).first()

    def __repr__(self):
        return f'<Category {self.name}>'
