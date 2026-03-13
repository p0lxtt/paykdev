from flask import render_template, redirect, url_for, flash, request, abort, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models.category import Category
from app.models.thread import Thread
from app.models.post import Post
from app.models.user import User
from app.utils import slugify, make_unique_slug, render_markdown
from . import forum_bp
from .forms import ThreadForm, PostForm, SearchForm
from datetime import datetime

def admin_or_owner_required(obj, user):
    if not user.is_authenticated:
        abort(403)
    if user.is_admin() or obj.user_id == user.id:
        return True
    abort(403)

@forum_bp.route('/')
def index():
    categories = Category.query.filter_by(is_active=True).order_by(Category.order).all()
    recent_threads = Thread.query.order_by(Thread.created_at.desc()).limit(15).all()
    stats = {
        'threads': Thread.query.count(),
        'posts':   Post.query.count(),
        'members': User.query.filter_by(is_banned=False).count(),
    }
    return render_template('forum/index.html', categories=categories,
                           recent_threads=recent_threads, stats=stats, title='Forum')

@forum_bp.route('/category/<slug>')
def category(slug):
    cat = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['THREADS_PER_PAGE']
    threads = Thread.query.filter_by(category_id=cat.id)\
        .order_by(Thread.is_pinned.desc(), Thread.updated_at.desc())\
        .paginate(page=page, per_page=per_page)
    return render_template('forum/category.html', category=cat, threads=threads, title=cat.name)

@forum_bp.route('/thread/<slug>', methods=['GET', 'POST'])
def thread(slug):
    t = Thread.query.filter_by(slug=slug).first_or_404()
    t.view_count += 1
    db.session.commit()

    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['POSTS_PER_PAGE']
    posts = Post.query.filter_by(thread_id=t.id, is_deleted=False)\
        .order_by(Post.created_at.asc())\
        .paginate(page=page, per_page=per_page)

    form = PostForm()
    if form.validate_on_submit():
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if t.is_locked and not current_user.is_admin():
            flash('Bu thread kilitlenmiş.', 'warning')
            return redirect(url_for('forum.thread', slug=slug))
        post = Post(content=form.content.data, user_id=current_user.id, thread_id=t.id)
        db.session.add(post)
        current_user.post_count += 1
        current_user.update_rank()
        t.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Yanıtınız gönderildi.', 'success')
        last_page = (Post.query.filter_by(thread_id=t.id, is_deleted=False).count() - 1) // per_page + 1
        return redirect(url_for('forum.thread', slug=slug, page=last_page) + f'#post-{post.id}')
    return render_template('forum/thread.html', thread=t, posts=posts, form=form,
                           render_markdown=render_markdown, title=t.title)

@forum_bp.route('/category/<cat_slug>/new-thread', methods=['GET', 'POST'])
@login_required
def new_thread(cat_slug):
    cat = Category.query.filter_by(slug=cat_slug, is_active=True).first_or_404()
    form = ThreadForm()
    if form.validate_on_submit():
        base_slug = slugify(form.title.data)
        slug = make_unique_slug(base_slug, Thread)
        thread = Thread(title=form.title.data, slug=slug, content=form.content.data,
                        user_id=current_user.id, category_id=cat.id)
        db.session.add(thread)
        current_user.post_count += 1
        current_user.update_rank()
        db.session.commit()
        flash('Thread oluşturuldu!', 'success')
        return redirect(url_for('forum.thread', slug=slug))
    return render_template('forum/new_thread.html', form=form, category=cat, title='Yeni Thread')

@forum_bp.route('/thread/<slug>/edit', methods=['GET', 'POST'])
@login_required
def edit_thread(slug):
    t = Thread.query.filter_by(slug=slug).first_or_404()
    admin_or_owner_required(t, current_user)
    form = ThreadForm(obj=t)
    if form.validate_on_submit():
        t.title = form.title.data
        t.content = form.content.data
        t.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Thread güncellendi.', 'success')
        return redirect(url_for('forum.thread', slug=slug))
    return render_template('forum/new_thread.html', form=form, category=t.category,
                           title='Thread Düzenle', edit=True)

@forum_bp.route('/thread/<slug>/delete', methods=['POST'])
@login_required
def delete_thread(slug):
    t = Thread.query.filter_by(slug=slug).first_or_404()
    admin_or_owner_required(t, current_user)
    cat_slug = t.category.slug
    db.session.delete(t)
    db.session.commit()
    flash('Thread silindi.', 'info')
    return redirect(url_for('forum.category', slug=cat_slug))

@forum_bp.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    admin_or_owner_required(post, current_user)
    form = PostForm(obj=post)
    if form.validate_on_submit():
        post.content = form.content.data
        post.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Yanıt güncellendi.', 'success')
        return redirect(url_for('forum.thread', slug=post.thread.slug))
    return render_template('forum/edit_post.html', form=form, post=post, title='Yanıt Düzenle')

@forum_bp.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    admin_or_owner_required(post, current_user)
    thread_slug = post.thread.slug
    post.is_deleted = True
    db.session.commit()
    flash('Yanıt silindi.', 'info')
    return redirect(url_for('forum.thread', slug=thread_slug))

@forum_bp.route('/search')
def search():
    q = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    results = None
    if q and len(q) >= 2:
        results = Thread.query.filter(
            db.or_(Thread.title.ilike(f'%{q}%'), Thread.content.ilike(f'%{q}%'))
        ).order_by(Thread.updated_at.desc()).paginate(page=page, per_page=20)
    return render_template('forum/search.html', q=q, results=results, title='Arama')