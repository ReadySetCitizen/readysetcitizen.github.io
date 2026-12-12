"""Build the static edition with one download per public directory."""
import json
import shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import civics_live as live

site = Path('_site')
(site / 'officials').mkdir(parents=True, exist_ok=True)
for asset in ('inter.woff2', 'Inter-LICENSE.txt', 'robots.txt', 'sitemap.xml', 'social.png', 'favicon.svg', 'feedback.js'):
    shutil.copy(asset, site)
shutil.copy('googleb26fcfab3acff630.html', site / 'googleb26fcfab3acff630.html')
shutil.copytree('audio', site / 'audio', dirs_exist_ok=True)
shutil.copytree('voices', site / 'voices', dirs_exist_ok=True)
html = Path('index.html').read_text(encoding='utf8')
(site / 'index.html').write_text(html.replace('<head>', '<head><meta name="static-site">'), encoding='utf8')

def download(key):
    try:
        return live.fetch(key)
    except Exception as error:
        print(key, error)
        return None

with ThreadPoolExecutor(4) as pool:
    feeds = dict(zip(live.SOURCES, pool.map(download, live.SOURCES)))
if not any(feeds.values()):
    raise RuntimeError('No directory available')
success = 0
for code, name in live.STATES.items():
    result = live.refresh(code, name, feeds)
    success += bool(result['data'])
    if result['errors']:
        print(code, result['errors'])
    (site / 'officials' / (code + '.json')).write_text(json.dumps(result))
if not success:
    raise RuntimeError('No answers recognized')
