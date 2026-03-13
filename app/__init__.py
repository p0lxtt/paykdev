import os
from flask import Flask, render_template
from config import config
from app.extensions import db, migrate, login_manager, bcrypt, csrf, limiter

def create_app(env=None):
    app = Flask(__name__)
    cfg = config.get(env or 'default', config['default'])
    app.config.from_object(cfg)

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Register blueprints
    from app.blueprints.auth import auth_bp
    from app.blueprints.forum import forum_bp
    from app.blueprints.user import user_bp
    from app.blueprints.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(forum_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)

    # Import models so Flask-Migrate sees them
    from app.models import User, Rank, Category, Thread, Post

    # Template filters
    from app.utils import render_markdown
    app.jinja_env.filters['markdown'] = render_markdown

    # Context processor - navbar kategorileri
    @app.context_processor
    def inject_globals():
        try:
            from app.models.category import Category as Cat
            categories = Cat.query.filter_by(is_active=True).order_by(Cat.order).all()
        except Exception:
            categories = []
        return dict(nav_categories=categories)

    # Error handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    return app
