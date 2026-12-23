"""Retired Interview routes must not load code or disturb normal study."""
import os
import sys
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launch

URL = os.environ.get('TEST_URL', 'http://localhost:3000/')
RETIRED = ['audio/jenny/preview.mp3', 'audio/guy/c1.mp3', 'audio/aria/w1.mp3', 'interview/bank.json', 'interview/view.mjs', 'interview/coaching.mjs',
           'interview/jenny/greeting-01.mp3', 'guides/interview.html']
def absent(base):
    for path in RETIRED:
        try:
            urlopen(base+path, timeout=10)
        except HTTPError as e:
            assert e.code == 404, path
        else:
            raise AssertionError('Retired asset served: '+path)
absent(URL)
with launch.ThreadingHTTPServer((launch.HOST, 0), launch.Handler) as server:
    old = launch.PORT
    launch.PORT = server.server_port
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        absent(f'http://{launch.HOST}:{launch.PORT}/')
    finally:
        server.shutdown()
        launch.PORT = old
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium')
    for year in (2008, 2025):
        p = b.new_page()
        errors, requests = [], []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.on('request', lambda r: requests.append(r.url))
        p.add_init_script('''localStorage.setItem('citizenship-exam-version','YEAR');
          localStorage.setItem('readysetcitizen-setup-exam-v1','YEAR');
          const location={state:'CA',district:'39',zip:'92508'};
          localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify(location));
          localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({...location,exam:YEAR}));'''.replace('YEAR', str(year)))
        p.goto(URL+'#interviewPanel')
        p.click('#welcomeContinue')
        assert p.is_visible('#homePanel')
        assert p.locator('#interviewPanel,[data-nav=interviewPanel]').count() == 0
        p.click('nav [data-nav=practicePanel]')
        assert p.is_visible('#practicePanel')
        assert p.locator('#mode option[value=civics]').count() == 1
        for width in (320, 390, 768, 1200):
            p.set_viewport_size({'width':width, 'height':800})
            for _ in range(2):
                p.click('#themeToggle')
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors, errors
        assert not any('/interview/' in url for url in requests)
        p.close()
    b.close()
print('Retired assets return 404 on static and launcher editions; both exams, deep links, themes and widths passed')
