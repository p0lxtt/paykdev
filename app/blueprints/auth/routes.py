import requests
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db, limiter
from app.models.user import User
from app.models.rank import Rank
from . import auth_bp
from .forms import RegisterForm, LoginForm


def verify_recaptcha(token: str) -> bool:
    """Google reCAPTCHA v2 token'ını doğrula."""
    secret = current_app.config.get('RECAPTCHA_SECRET_KEY', '')
    if not secret:
        return True  # key tanımlı değilse geç
    try:
        resp = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data={'secret': secret, 'response': token},
            timeout=5
        )
        return resp.json().get('success', False)
    except Exception:
        return False  # bağlantı hatası → formu engelle


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('forum.index'))
    form = RegisterForm()
    if form.validate_on_submit():
        # reCAPTCHA kontrolü
        if current_app.config.get('RECAPTCHA_ENABLED'):
            token = request.form.get('g-recaptcha-response', '')
            if not token or not verify_recaptcha(token):
                flash('Robot doğrulaması başarısız. Lütfen tekrar deneyin.', 'danger')
                return render_template('auth/register.html', form=form, title='Kayıt Ol')

        default_rank = Rank.query.filter_by(name='Yeni Üye').first()
        user = User(
            username=form.username.data,
            email=form.email.data,
            rank_id=default_rank.id if default_rank else None
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Kayıt başarılı! Giriş yapabilirsiniz.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html', form=form, title='Kayıt Ol')


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('forum.index'))
    form = LoginForm()
    if form.validate_on_submit():
        # reCAPTCHA kontrolü
        if current_app.config.get('RECAPTCHA_ENABLED'):
            token = request.form.get('g-recaptcha-response', '')
            if not token or not verify_recaptcha(token):
                flash('Robot doğrulaması başarısız. Lütfen tekrar deneyin.', 'danger')
                return render_template('auth/login.html', form=form, title='Giriş Yap')

        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            if user.is_banned:
                flash(f'Hesabınız yasaklandı. Sebep: {user.ban_reason}', 'danger')
                return redirect(url_for('auth.login'))
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('forum.index'))
        flash('E-posta veya şifre hatalı.', 'danger')
    return render_template('auth/login.html', form=form, title='Giriş Yap')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Çıkış yapıldı.', 'info')
    return redirect(url_for('forum.index'))
