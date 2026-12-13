"""Fresh, legacy, returning and storage-error setup with offline fixtures."""
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright
html = Path('index.html').read_text(encoding='utf-8').replace('<head>', '<head><meta name="static-site">')
fixture = {'congress':119,'validUntil':'2027-01-03T17:00:00Z','matches':{'01001':['MA-1','MA-2'],'99501':['AK-0']}}
origin='https://study.test/'
def prepare(browser, legacy=False, local=False, deny=False):
    page=browser.new_page()
    page.clock.set_fixed_time(datetime(2026,12,12,tzinfo=timezone.utc))
    if legacy:
        page.add_init_script("""if(!localStorage.getItem('legacy-seeded')){
          localStorage.setItem('legacy-seeded','1');
          localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39'}));
          localStorage.setItem('citizenship-exam-version','2008');
        }""")
    if deny:
        page.add_init_script("Storage.prototype.setItem=function(){throw new Error('storage denied')}")
    def serve(r):
        u=r.request.url
        if u.split('#')[0]==origin:
            r.fulfill(body=html.replace('<meta name="static-site">','') if local else html,content_type='text/html')
        elif u.endswith('zip-districts.json'):
            r.fulfill(json=fixture)
        elif '/api/civics/zip?' in u:
            r.fulfill(json={'matches':[{'state':'AK','district':'0','name':'Test Member'}]})
        elif '/officials/' in u or '/api/civics/live?' in u:
            r.fulfill(json={'checkedAt':'2026-12-12T00:00:00Z','data':{'house':{'0':'Test Member','1':'Test One','2':'Test Two','39':'Test Previous'},'senate':['Test A','Test B']},'errors':{}})
        else:r.abort()
    page.route('**/*',serve)
    return page
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for year in [2008,2025]:
        p=prepare(b); errors=[]; p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(origin+'#practicePanel');p.click('#welcomeContinue')
        assert p.is_visible('#homePanel') and p.evaluate('deck.length')==0
        assert p.evaluate('civicProfile.state')==''
        for panel in ['questionsPanel','notebook','progressPanel','practicePanel']:
            p.evaluate("panel=>location.hash=panel",panel)
            p.wait_for_function("location.hash==='#homePanel'")
            assert p.is_visible('#homePanel')
        assert not p.is_visible('#homeResume')
        assert not p.is_visible('#homePanel [href="#practicePanel"]')
        assert ' '.join(p.locator('#homeSetup [aria-current=step]').inner_text().split())=='1 Choose test'
        assert p.locator('#homePanel [data-exam]').count()==2
        assert not p.is_visible('.side-nav .quick-modes >> nth=0')
        assert not p.is_visible('#examVersionTrigger')
        p.click('nav [data-nav=questionsPanel]');assert p.is_visible('#homePanel')
        p.evaluate("document.querySelector('.side-nav [data-mode=cexam]').click()")
        assert p.is_visible('#homePanel')
        p.click('nav [data-nav=practicePanel]');assert p.is_visible('#homePanel')
        p.locator(f'[data-exam="{year}"]').focus()
        p.keyboard.press('Enter')
        assert p.is_visible('#settingsPanel')
        assert ' '.join(p.locator('#locationSteps [aria-current=step]').inner_text().split())=='2 Confirm location'
        assert not p.is_visible('#currentAnswersDetails')
        assert p.locator('#selectedTestText').inner_text()==f'{year} civics test'
        assert p.input_value('#examVersion')==str(year)
        p.click('#saveSetup');assert 'five-digit' in p.inner_text('#setupStatus')
        p.fill('#profileZip','01001');p.click('#lookupZip')
        p.wait_for_selector('#zipChoices button');assert p.locator('#zipChoices button').count()==2
        p.click('#saveSetup');assert 'state' in p.inner_text('#setupStatus')
        p.get_by_role('button',name='Massachusetts · District 2').click()
        p.wait_for_function('!refreshBusy')
        p.click('#saveSetup');assert p.is_visible('#practicePanel')
        assert p.evaluate('setupReady()')
        p.click('nav [data-nav=settingsPanel]')
        assert p.is_visible('#currentAnswersDetails')
        p.click('nav [data-nav=homePanel]')
        assert p.is_visible('#homeResume') and not p.is_visible('#homeSetup')
        p.click('#changeExamHome')
        assert p.is_visible('#homeSetup') and not p.is_visible('#homeResume')
        p.click('#cancelExamChange')
        p.click('#homeResume [data-nav=practicePanel]')
        assert p.is_visible('#examVersionTrigger')
        assert p.evaluate('examVersion')==year
        p.evaluate("saveGrade(false,'synthetic')")
        saved=p.evaluate('JSON.stringify(records)')
        p.reload();p.wait_for_selector('#practicePanel')
        assert p.evaluate('setupReady()') and p.evaluate('JSON.stringify(records)')==saved
        p.click('nav [data-nav=settingsPanel]');p.fill('#profileZip','00000')
        p.click('#lookupZip');p.wait_for_function("document.querySelector('#zipStatus').textContent.includes('No matching')")
        p.click('nav [data-nav=practicePanel]');assert p.is_visible('#settingsPanel')
        p.select_option('#profileState','CA');p.select_option('#profileDistrict','39')
        assert p.input_value('#profileZip')=='00000'
        p.click('#saveSetup');assert p.is_visible('#practicePanel')
        assert p.evaluate('JSON.stringify(records)')==saved
        for width in [320,390,768,1200]:
            p.set_viewport_size({'width':width,'height':760})
            p.click('nav [data-nav=homePanel]')
            for _ in range(2):
                p.click('#themeToggle')
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.click('#changeExamHome')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.click(f'[data-exam="{year}"]')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        p.close()
    p=prepare(b,legacy=True);p.goto(origin);p.click('#welcomeContinue')
    assert not p.evaluate('setupReady()')
    p.click('[data-exam="2008"]');assert p.input_value('#profileState')=='CA'
    p.fill('#profileZip','92508');p.click('#saveSetup');assert p.is_visible('#practicePanel');p.close()
    for local,deny in [(True,False),(False,True)]:
        p=prepare(b,local=local,deny=deny);p.goto(origin);p.click('#welcomeContinue')
        p.click('[data-exam="2025"]');p.fill('#profileZip','99501');p.click('#lookupZip')
        p.get_by_role('button',name='Alaska · At-large').click();p.click('#saveSetup')
        assert p.is_visible('#practicePanel') and p.evaluate('setupReady()')
        if deny:assert 'session only' in p.inner_text('#practicePanel')
        p.close()
    b.close()
print('Onboarding: fresh, legacy, both exams, protected routes, progress, storage failure, local ZIP and mobile fixtures passed')
