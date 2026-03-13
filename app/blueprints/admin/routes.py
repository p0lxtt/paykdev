from functools import wraps
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models.user import User
from app.models.category import Category
from app.models.thread import Thread
from app.models.post import Post
from app.models.rank import Rank
from app.utils import slugify, make_unique_slug
from . import admin_bp
from .forms import CategoryForm, BanUserForm, RankChangeForm

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    stats = {
        'users': User.query.count(),
        'threads': Thread.query.count(),
        'posts': Post.query.count(),
        'categories': Category.query.count(),
        'banned': User.query.filter_by(is_banned=True).count(),
    }
    recent_users = User.query.order_by(User.joined_at.desc()).limit(5).all()
    recent_threads = Thread.query.order_by(Thread.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats,
                           recent_users=recent_users, recent_threads=recent_threads,
                           title='Admin Paneli')

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.joined_at.desc()).paginate(page=page, per_page=30)
    return render_template('admin/users.html', users=users, title='Kullanıcılar')

@admin_bp.route('/users/<int:user_id>/ban', methods=['GET', 'POST'])
@login_required
@admin_required
def ban_user(user_id):
    user = User.query.get_or_404(user_id)
    form = BanUserForm()
    if form.validate_on_submit():
        user.is_banned = True
        user.ban_reason = form.reason.data
        db.session.commit()
        flash(f'{user.username} banlandı.', 'warning')
        return redirect(url_for('admin.users'))
    return render_template('admin/ban_user.html', user=user, form=form, title='Kullanıcı Banla')

@admin_bp.route('/users/<int:user_id>/unban', methods=['POST'])
@login_required
@admin_required
def unban_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_banned = False
    user.ban_reason = ''
    db.session.commit()
    flash(f'{user.username} banı kaldırıldı.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/users/<int:user_id>/rank', methods=['GET', 'POST'])
@login_required
@admin_required
def change_rank(user_id):
    user = User.query.get_or_404(user_id)
    form = RankChangeForm()
    form.rank_id.choices = [(r.id, r.name) for r in Rank.query.all()]
    if form.validate_on_submit():
        user.rank_id = form.rank_id.data
        db.session.commit()
        flash(f'{user.username} rütbesi güncellendi.', 'success')
        return redirect(url_for('admin.users'))
    form.rank_id.data = user.rank_id
    return render_template('admin/change_rank.html', user=user, form=form, title='Rütbe Değiştir')

@admin_bp.route('/categories')
@login_required
@admin_required
def categories():
    cats = Category.query.order_by(Category.order).all()
    return render_template('admin/categories.html', categories=cats, title='Kategoriler')

@admin_bp.route('/categories/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_category():
    form = CategoryForm()
    if form.validate_on_submit():
        slug = make_unique_slug(slugify(form.name.data), Category)
        cat = Category(
            name=form.name.data, slug=slug,
            description=form.description.data,
            icon=form.icon.data or '📁',
            color=form.color.data or '#58a6ff',
            order=form.order.data,
            is_active=form.is_active.data
        )
        db.session.add(cat)
        db.session.commit()
        flash('Kategori oluşturuldu.', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/category_form.html', form=form, title='Yeni Kategori')

@admin_bp.route('/categories/<int:cat_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    form = CategoryForm(obj=cat)
    if form.validate_on_submit():
        cat.name = form.name.data
        cat.description = form.description.data
        cat.icon = form.icon.data or '📁'
        cat.color = form.color.data or '#58a6ff'
        cat.order = form.order.data
        cat.is_active = form.is_active.data
        db.session.commit()
        flash('Kategori güncellendi.', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/category_form.html', form=form, cat=cat, title='Kategori Düzenle')

@admin_bp.route('/categories/<int:cat_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    db.session.delete(cat)
    db.session.commit()
    flash('Kategori silindi.', 'info')
    return redirect(url_for('admin.categories'))

@admin_bp.route('/threads')
@login_required
@admin_required
def threads():
    page = request.args.get('page', 1, type=int)
    threads = Thread.query.order_by(Thread.created_at.desc()).paginate(page=page, per_page=30)
    return render_template('admin/threads.html', threads=threads, title='Threadler')

@admin_bp.route('/threads/<int:thread_id>/pin', methods=['POST'])
@login_required
@admin_required
def pin_thread(thread_id):
    t = Thread.query.get_or_404(thread_id)
    t.is_pinned = not t.is_pinned
    db.session.commit()
    flash(f'Thread {"sabitlendi" if t.is_pinned else "sabit kaldırıldı"}.', 'success')
    return redirect(request.referrer or url_for('admin.threads'))

@admin_bp.route('/threads/<int:thread_id>/lock', methods=['POST'])
@login_required
@admin_required
def lock_thread(thread_id):
    t = Thread.query.get_or_404(thread_id)
    t.is_locked = not t.is_locked
    db.session.commit()
    flash(f'Thread {"kilitlendi" if t.is_locked else "kilit açıldı"}.', 'success')
    return redirect(request.referrer or url_for('admin.threads'))

@admin_bp.route('/threads/<int:thread_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_thread(thread_id):
    t = Thread.query.get_or_404(thread_id)
    db.session.delete(t)
    db.session.commit()
    flash('Thread silindi.', 'info')
    return redirect(url_for('admin.threads'))

@admin_bp.route('/threads/<int:thread_id>/move', methods=['POST'])
@login_required
@admin_required
def move_thread(thread_id):
    t = Thread.query.get_or_404(thread_id)
    new_cat_id = request.form.get('category_id', type=int)
    if new_cat_id:
        t.category_id = new_cat_id
        db.session.commit()
        flash('Thread taşındı.', 'success')
    return redirect(request.referrer or url_for('admin.threads'))
