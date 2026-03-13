import re
import bleach
import markdown
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.formatters import HtmlFormatter
from markupsafe import Markup

ALLOWED_TAGS = [
    'p', 'br', 'strong', 'em', 'ul', 'ol', 'li', 'code', 'pre',
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'a', 'img',
    'table', 'thead', 'tbody', 'tr', 'th', 'td', 'hr', 'del', 'ins'
]
ALLOWED_ATTRS = {
    '*': ['class'],
    'a': ['href', 'title', 'rel'],
    'img': ['src', 'alt', 'title'],
    'code': ['class'],
    'pre': ['class'],
}

class HighlightRenderer:
    def block_code(self, code, language=None, **kwargs):
        if language:
            try:
                lexer = get_lexer_by_name(language, stripall=True)
            except Exception:
                lexer = TextLexer()
        else:
            lexer = TextLexer()
        formatter = HtmlFormatter(cssclass='highlight', wrapcode=True)
        return highlight(code, lexer, formatter)

def render_markdown(text):
    md = markdown.Markdown(extensions=[
        'fenced_code', 'tables', 'nl2br', 'sane_lists',
        'codehilite', 'toc'
    ], extension_configs={
        'codehilite': {'css_class': 'highlight', 'guess_lang': False}
    })
    html = md.convert(text)
    clean = bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True)
    return Markup(clean)

def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    text = re.sub(r'^-+|-+$', '', text)
    return text

def make_unique_slug(base_slug, model, existing_id=None):
    from app.extensions import db
    slug = base_slug
    counter = 1
    while True:
        query = model.query.filter_by(slug=slug)
        if existing_id:
            query = query.filter(model.id != existing_id)
        if not query.first():
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1
