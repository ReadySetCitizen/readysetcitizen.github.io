"""Build the static edition with one download per public directory."""
from datetime import datetime, timezone
import hashlib
import json
import shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import civics_live as live
from tools.speech_page import render as speech_page
from zip_districts import START_120, END_120, prepare_site

site = Path('_site')
(site / 'officials').mkdir(parents=True, exist_ok=True)
for asset in ('inter.woff2', 'Inter-LICENSE.txt', 'robots.txt', 'sitemap.xml', 'social.png', 'favicon.svg', 'favicon.png', 'feedback.js'):
    shutil.copy(asset, site)
shutil.copy('googleb26fcfab3acff630.html', site / 'googleb26fcfab3acff630.html')
# An incremental build must not republish retired narration.
for retired in ('jenny', 'guy', 'aria'):
    shutil.rmtree(site / 'audio' / retired, ignore_errors=True)
shutil.copytree('audio', site / 'audio', dirs_exist_ok=True,
                ignore=shutil.ignore_patterns('jenny', 'guy', 'aria'))
# Remove retired assets even when rebuilding an existing output directory.
shutil.rmtree(site / 'interview', ignore_errors=True)
(site / 'guides' / 'interview.html').unlink(missing_ok=True)
shutil.copytree('voices', site / 'voices', dirs_exist_ok=True)
shutil.copytree('guides', site / 'guides', dirs_exist_ok=True)
html = Path('index.html').read_text(encoding='utf8')
# Version the actual script filename so old cached scripts cannot override updates.
feedback = Path('feedback.js').read_bytes()
feedback_name = 'feedback.' + hashlib.sha256(feedback).hexdigest()[:16] + '.js'
(site / feedback_name).write_bytes(feedback)
script = 'src="feedback.js"'
if html.count(script) != 1:
    raise RuntimeError('Expected one feedback script reference')
html = html.replace(script, f'src="{feedback_name}"')
(site / 'index.html').write_text(html.replace('<head>', '<head><meta name="static-site">'), encoding='utf8')

(site / 'speech-check.html').write_text(speech_page(), encoding='utf8')

# Publish the reviewed successor in advance for tabs spanning the term change.
successor = site / 'zip-districts-120.json'
successor.unlink(missing_ok=True)
if datetime.now(timezone.utc) < END_120:
    try:
        prepare_site(successor, now=START_120)
    except Exception as error:
        print('120th district map unavailable:', error)

# ZIP lookup is optional; a Census outage must not prevent other study updates.
try:
    prepare_site(site / 'zip-districts.json')
except Exception as error:
    (site / 'zip-districts.json').unlink(missing_ok=True)
    print('ZIP lookup unavailable; manual selection remains available:', error)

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
