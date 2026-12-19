"""Validate published local links and fragments; no external probes or form sends."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote

ROOT = Path('_site').resolve()
ORIGIN = 'https://readysetcitizen.github.io/'


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag in ('a', 'link') and attrs.get('href'):
            self.links.append(attrs['href'])


pages = {p: Links(p.read_text()) for p in ROOT.rglob('*.html')}
checked, external = 0, set()
for page, doc in pages.items():
    base = urljoin(ORIGIN, page.relative_to(ROOT).as_posix())
    for href in doc.links:
        target = urlsplit(urljoin(base, href))
        assert target.scheme in ('http', 'https'), (page.name, href)
        if target.netloc != 'readysetcitizen.github.io':
            external.add(target.geturl())
            continue
        path = (ROOT / unquote(target.path).lstrip('/')).resolve()
        assert path.is_relative_to(ROOT), href
        if path.is_dir():
            path /= 'index.html'
        assert path.is_file(), (page.name, href)
        if target.fragment and path in pages:
            assert unquote(target.fragment) in pages[path].ids, (page.name, href)
        checked += 1
print(f'Published links: {checked} local links/fragments passed across {len(pages)} HTML files; {len(external)} external URLs require separate access checks')
