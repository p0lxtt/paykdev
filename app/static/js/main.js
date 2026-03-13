/* PAYKDEV — main.js v3 */

/* ── Scroll progress bar ── */
const bar = document.createElement('div');
bar.id = 'scroll-bar';
document.body.prepend(bar);
window.addEventListener('scroll', () => {
  const pct = window.scrollY / (document.body.scrollHeight - window.innerHeight);
  bar.style.transform = `scaleX(${Math.min(pct, 1)})`;
}, {passive: true});

/* ── User dropdown (mobile fallback) ── */
document.querySelectorAll('.user-menu-btn').forEach(btn => {
  btn.addEventListener('click', e => {
    e.stopPropagation();
    const d = btn.nextElementSibling;
    const open = d.style.display === 'block';
    d.style.display = open ? '' : 'block';
  });
});
document.addEventListener('click', () => {
  document.querySelectorAll('.user-dropdown').forEach(d => d.style.display = '');
});

/* ── Auto-grow textarea ── */
document.querySelectorAll('.form-textarea').forEach(el => {
  const resize = () => {
    el.style.height = 'auto';
    el.style.height = Math.max(120, el.scrollHeight) + 'px';
  };
  el.addEventListener('input', resize);
  resize();
});

/* ── Flash auto-dismiss ── */
setTimeout(() => {
  document.querySelectorAll('.flash').forEach(el => {
    el.style.transition = 'opacity .4s, transform .4s';
    el.style.opacity = '0';
    el.style.transform = 'translateY(-4px)';
    setTimeout(() => el.remove(), 400);
  });
}, 4000);

/* ── Staggered thread list animation ── */
document.querySelectorAll('.thread-item').forEach((el, i) => {
  el.style.animationDelay = `${i * 25}ms`;
});
document.querySelectorAll('.post-card').forEach((el, i) => {
  el.style.animationDelay = `${i * 40}ms`;
});

/* ── Smooth anchor scroll for post links ── */
document.querySelectorAll('a[href*="#post-"]').forEach(a => {
  a.addEventListener('click', e => {
    const id = a.getAttribute('href').split('#')[1];
    const el = document.getElementById(id);
    if (el) {
      e.preventDefault();
      el.scrollIntoView({behavior: 'smooth', block: 'center'});
      el.style.transition = 'box-shadow .4s';
      el.style.boxShadow = '0 0 0 2px var(--accent)';
      setTimeout(() => el.style.boxShadow = '', 1800);
    }
  });
});

/* ── Ripple effect on buttons ── */
document.querySelectorAll('.btn').forEach(btn => {
  btn.addEventListener('click', function(e) {
    const r = document.createElement('span');
    const rect = btn.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    r.style.cssText = `
      position:absolute;border-radius:50%;
      width:${size}px;height:${size}px;
      left:${e.clientX - rect.left - size/2}px;
      top:${e.clientY - rect.top - size/2}px;
      background:rgba(255,255,255,.12);
      transform:scale(0);pointer-events:none;
      animation:ripple .5s ease-out forwards;
    `;
    btn.appendChild(r);
    setTimeout(() => r.remove(), 500);
  });
});

/* Ripple keyframe */
const style = document.createElement('style');
style.textContent = '@keyframes ripple{to{transform:scale(2.5);opacity:0}}';
document.head.appendChild(style);

/* ── Confirm dialogs ── */
document.querySelectorAll('[data-confirm]').forEach(el => {
  el.addEventListener('click', function(e) {
    if (!confirm(this.dataset.confirm)) e.preventDefault();
  });
});
