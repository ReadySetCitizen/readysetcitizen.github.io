"""Check the built site or a public deployment without changing user data."""
import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

root = 'https://readysetcitizen.github.io/'
url = os.environ.get('TEST_URL','http://localhost:3000/')

def read(name):
    with urlopen(url + name, timeout=20) as response:
        assert response.status == 200
        return response.read()

for asset in ['googleb26fcfab3acff630.html','feedback.js','social.png','favicon.svg','inter.woff2']:
    assert read(asset) == Path(asset).read_bytes(), asset
assert root+'sitemap.xml' in read('robots.txt').decode()
assert ET.fromstring(read('sitemap.xml')).findtext('.//{*}loc') == root
assert 'Free U.S. citizenship practice test' in read('').decode()

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = b.new_page()
    p.add_init_script("""
    if(!localStorage.getItem('readysetcitizen-setup-v1')) {
      localStorage.setItem('citizenship-exam-version','2008');
      localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
    }
    """)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.set_default_timeout(6000)
    p.goto(url)
    assert p.locator('link[rel=canonical]').get_attribute('href') == root
    assert json.loads(p.locator('script[type="application/ld+json"]').text_content())['url'] == root
    assert p.locator('meta[property="og:image"]').get_attribute('content') == root+'social.png'
    p.click('#welcomeContinue')
    for width in [320,390,768,1200]:
        p.set_viewport_size({'width':width,'height':760})
        for _ in range(2):
            p.click('#themeToggle')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.click('#feedbackOpen')
            assert p.evaluate('feedbackDialog.scrollWidth<=feedbackDialog.clientWidth')
            p.keyboard.press('Escape')
    p.click('nav [href="#questionsPanel"]')
    assert p.is_visible('#questionsPanel')
    p.go_back()
    p.wait_for_selector('#homePanel')
    p.click('#homePanel [href="#practicePanel"]')
    assert p.is_visible('#practicePanel')
    for year,limit,needed in [(2008,10,6),(2025,20,12)]:
        p.evaluate('year=>{changeVersion(year);saveSetup()}',year)
        for correct in [True,False]:
            p.click('nav [href="#homePanel"]')
            p.click('#homePanel [href="#practicePanel"]')
            p.evaluate("document.querySelector('#mode').value='cexam';start()")
            assert p.evaluate('deck.length')==limit
            for attempt in range(needed if correct else limit-needed+1):
                assert not p.evaluate('done')
                p.evaluate('ok=>saveGrade(ok,"synthetic")',correct)
                p.click('#next')
            assert p.evaluate('done')
            assert p.inner_text('#result').startswith('PASS')==correct
    assert not errors, errors
    print('Site assets, metadata, navigation, viewport, dialogs and exam thresholds passed')
