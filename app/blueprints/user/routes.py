from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.user import User
from app.models.post import Post
from app.models.thread import Thread
from . import user_bp
from .forms import ProfileForm, PasswordChangeForm

@user_bp.route('/<username>')
def profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    recent_posts = Post.query.filter_by(user_id=user.id, is_deleted=False)\
        .order_by(Post.created_at.desc()).limit(5).all()
    recent_threads = Thread.query.filter_by(user_id=user.id)\
        .order_by(Thread.created_at.desc()).limit(5).all()
    return render_template('user/profile.html', user=user,
                           recent_posts=recent_posts,
                           recent_threads=recent_threads,
                           title=user.username)

@user_bp.route('/settings/profile', methods=['GET', 'POST'])
@login_required
def settings():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.bio = form.bio.data
        current_user.website = form.website.data
        current_user.location = form.location.data
        db.session.commit()
        flash('Profil güncellendi.', 'success')
        return redirect(url_for('user.settings'))
    return render_template('user/settings.html', form=form, title='Profil Ayarları')

@user_bp.route('/settings/password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = PasswordChangeForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Mevcut şifre hatalı.', 'danger')
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('Şifre başarıyla değiştirildi.', 'success')
    return render_template('user/change_password.html', form=form, title='Şifre Değiştir')
