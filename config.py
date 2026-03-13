import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'paykdev-gizli-anahtar-degistir'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'paykdev.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    DEBUG = False
    POSTS_PER_PAGE = 20
    THREADS_PER_PAGE = 25
    RATELIMIT_DEFAULT = "200 per day;50 per hour"
    RATELIMIT_STORAGE_URL = "memory://"

    # Google reCAPTCHA v2
    RECAPTCHA_SITE_KEY   = os.environ.get('RECAPTCHA_SITE_KEY', '')
    RECAPTCHA_SECRET_KEY = os.environ.get('RECAPTCHA_SECRET_KEY', '')
    RECAPTCHA_ENABLED    = os.environ.get('RECAPTCHA_ENABLED', 'false').lower() == 'true'

class DevelopmentConfig(Config):
    DEBUG = True
    RECAPTCHA_ENABLED = False   # geliştirmede kapalı

class ProductionConfig(Config):
    DEBUG = False
    RECAPTCHA_ENABLED = True    # canlıda otomatik açık

config = {
    'development': DevelopmentConfig,
    'production':  ProductionConfig,
    'default':     DevelopmentConfig
}
