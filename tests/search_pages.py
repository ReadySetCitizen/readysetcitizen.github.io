"""Validate crawlable public guides, metadata, favicon and explicit launcher routes."""
import json
import os
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import launch

ROOT='https://readysetcitizen.github.io/'
URL=os.environ.get('TEST_URL','http://localhost:3000/')
PAGES=["guides/","guides/2008-civics.html","guides/2025-civics.html","guides/reading.html","guides/writing.html","guides/faq.html","guides/privacy.html"]
def get(base,path):
    with urlopen(base+path,timeout=15) as r:
        return r.read(),r.headers.get_content_type()
def local_file(path):
    return Path(path+'index.html' if path.endswith('/') else path)
def check_assets(base):
    data,mime=get(base,'favicon.png')
    assert mime=='image/png' and data==Path('favicon.png').read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==(96,96)
    for path in PAGES+['guides/style.css']:
        data,mime=get(base,path)
        assert data==local_file(path).read_bytes(),path
        assert mime==('text/css' if path.endswith('.css') else 'text/html'),path
check_assets(URL)
locs=[e.text for e in ET.fromstring(get(URL,'sitemap.xml')[0]).findall('.//{*}loc')]
assert locs==[ROOT]+[ROOT+path for path in PAGES]
with launch.ThreadingHTTPServer((launch.HOST,0),launch.Handler) as server:
    old=launch.PORT
    launch.PORT=server.server_port
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        base=f'http://{launch.HOST}:{launch.PORT}/'
        check_assets(base)
        for path in ['guides/unknown.html','guides/../index.html','guides/%2e%2e/launch.py']:
            try:
                get(base,path)
            except HTTPError as e:
                assert e.code==404,path
            else:
                raise AssertionError('Unexpected allowed path: '+path)
    finally:
        server.shutdown()
        launch.PORT=old

with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page(java_script_enabled=False)
    p.goto(URL)
    assert p.locator('a[href="guides/"]').count()==1
    assert p.locator('link[rel="icon"][sizes="96x96"]').get_attribute('href')=='favicon.png'
    assert json.loads(p.locator('script[type="application/ld+json"]').text_content())['name']=='ReadySetCitizen'
    site=json.loads(p.locator('script[type="application/ld+json"]').text_content())
    assert site['alternateName']=='Ready Set Citizen' and site['url']==ROOT
    assert p.locator('meta[property="og:site_name"]').get_attribute('content')==site['name']
    assert p.locator('meta[property="og:image"]').get_attribute('content')==ROOT+'social.png'
    assert p.locator('link[rel=canonical]').get_attribute('href')==ROOT
    titles=set();descriptions=set()
    for path in PAGES:
        response=p.goto(URL+path)
        assert response.status==200
        assert p.locator('h1').count()==1
        assert p.locator('link[rel=canonical]').get_attribute('href')==ROOT+path
        assert p.locator('meta[property="og:url"]').get_attribute('content')==ROOT+path
        assert p.locator('article').inner_text().count(' ')>=100
        assert p.locator('article a.cta').count()==1
        titles.add(p.title())
        descriptions.add(p.locator('meta[name=description]').get_attribute('content'))
        for width in [320,390,768,1200]:
            p.set_viewport_size({'width':width,'height':760})
            for theme in ['light','dark']:
                p.emulate_media(color_scheme=theme)
                assert p.locator('h1').is_visible()
                # Evaluate in automation even with page scripts disabled.
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(path,width,theme)
        # The full related-page navigation is crawlable without app JS.
        assert p.locator('.related a').count()==len(PAGES)-1
    assert len(titles)==len(descriptions)==len(PAGES)
    app=b.new_page(reduced_motion='reduce',viewport={'width':360,'height':740})
    app.add_init_script("localStorage.setItem('civicready-disclaimer-v1','yes')")
    for route in ['homePanel','aboutPanel','settingsPanel']:
        app.goto(URL+'?keyboard='+route+'#'+route)
        app.wait_for_selector('#'+route)
        app.locator('#skipStudy').focus()
        app.keyboard.press('Enter')
        assert app.evaluate('document.activeElement.id')==route
        assert app.locator('nav[aria-label="Study navigation"] .nav-icon:not([aria-hidden=true])').count()==0
        app.keyboard.press('Tab')
        assert app.locator('#'+route+' :focus').count()==1,route
    b.close()
print('Search guides: seven static pages, eight sitemap URLs, PNG icon, launcher, metadata and responsive themes passed')
