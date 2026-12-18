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
def assert_target(page, selector):
    controls=page.locator(selector)
    assert controls.count()>0
    for control in controls.all():
        assert control.is_visible()
        assert control.evaluate("e=>e.classList.contains('setup-target') && getComputedStyle(e).outlineStyle==='solid' && parseFloat(getComputedStyle(e).outlineWidth)>=2")
    assert page.locator('#setupSpotlight,.setup-spotlight,.setup-guide,#homeGuide,#settingsGuide').count()==0

def assert_exam_card_clearance(page, selector):
    # Freeze the real outline animation at its widest point, including keyboard focus.
    result=page.evaluate("""selector=>{
        const cards=[...document.querySelectorAll(selector)];
        const expanded=cards.map(card=>{
            const animation=card.getAnimations().find(a=>a.animationName==='setupAttention');
            if(!animation)throw Error('Setup pulse missing');
            animation.pause();
            animation.currentTime=animation.effect.getTiming().duration*0.45;
            const rect=card.getBoundingClientRect(),style=getComputedStyle(card);
            const extent=parseFloat(style.outlineWidth)+parseFloat(style.outlineOffset);
            return {left:rect.left-extent,right:rect.right+extent,
                    top:rect.top-extent,bottom:rect.bottom+extent};
        });
        const [a,b]=expanded;
        const clearance=Math.max(b.left-a.right,a.left-b.right,b.top-a.bottom,a.top-b.bottom);
        return {clearance,expanded};
    }""",selector)
    assert result['clearance']>=5,result
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

with sync_playwright() as pw:
    b=pw.chromium.launch()
    # The simultaneous 2008 and 2025 outlines must remain separate at peak pulse.
    p=prepare(b)
    p.goto(origin);p.click('#welcomeContinue')
    for panel,selector in [('homePanel','#homeSetup [data-exam]'),('settingsPanel','#settingsExamChooser [data-settings-exam]')]:
        p.click(f'nav [data-nav={panel}]')
        for width in [320,390,768,1200]:
            p.set_viewport_size({'width':width,'height':760})
            for _ in range(2):
                p.click('#themeToggle')
                p.click('nav [data-nav=practicePanel]')
                assert p.is_visible(f'#{panel}')
                assert_exam_card_clearance(p,selector)
                p.locator(selector).first.focus()
                p.keyboard.press('Shift')
                p.evaluate('pulseSetupGuide()')
                assert_exam_card_clearance(p,selector)
    p.close()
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
        assert not p.is_visible('#saveSetup') and not p.is_visible('#stateField') and not p.is_visible('#districtField')
        p.evaluate('saveSetup()');assert 'five-digit' in p.inner_text('#setupStatus')
        p.fill('#profileZip','01001');assert not p.is_visible('#stateField') and not p.is_visible('#districtField')
        assert not p.is_visible('#saveSetup') and not p.is_visible('#manualDistrictFallback')
        p.click('#lookupZip')
        p.wait_for_selector('#zipChoices button');assert p.locator('#zipChoices button').count()==2
        assert not p.is_visible('#saveSetup') and not p.is_visible('#stateField') and not p.is_visible('#districtField')
        assert p.is_visible('#manualDistrictFallback')
        p.evaluate('saveSetup()');assert 'district' in p.inner_text('#setupStatus')
        p.get_by_role('button',name='Massachusetts · District 2').click()
        p.wait_for_function('!refreshBusy')
        assert not p.is_visible('#stateField') and not p.is_visible('#districtField')
        assert p.inner_text('#selectedLocation')=='Massachusetts · District 2 selected'
        p.click('#saveSetup');assert p.is_visible('#practicePanel')
        assert p.evaluate('setupReady()')
        p.click('nav [data-nav=settingsPanel]')
        assert p.is_visible('#currentAnswersDetails')
        # Returning learners can change a test in Settings without leaving it.
        p.click('#setupChangeTest')
        assert p.is_visible('#settingsExamChooser') and not p.is_visible('#profileZip')
        assert p.locator(f'[data-settings-exam="{year}"]').get_attribute('aria-pressed')=='true'
        p.click('#settingsCancelTest');assert p.is_visible('#profileZip') and p.evaluate('setupReady()')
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
        assert not p.is_visible('#saveSetup') and not p.is_visible('#stateField')
        p.evaluate('saveSetup()');assert not p.evaluate('setupReady()')
        p.click('#lookupZip');p.wait_for_function("document.querySelector('#zipStatus').textContent.includes('No matching')")
        p.click('nav [data-nav=practicePanel]');assert p.is_visible('#settingsPanel')
        assert p.is_visible('#stateField') and not p.is_visible('#districtField') and p.input_value('#profileState')==''
        assert not p.is_visible('#saveSetup')
        p.select_option('#profileState','CA');assert p.is_visible('#districtField') and not p.is_visible('#saveSetup')
        p.select_option('#profileDistrict','39')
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
    p.fill('#profileZip','92508');assert not p.is_visible('#saveSetup') and not p.is_visible('#stateField')
    p.click('#lookupZip');p.wait_for_function("document.querySelector('#zipStatus').textContent.includes('No matching')")
    assert p.input_value('#profileState')=='' and not p.is_visible('#districtField')
    p.select_option('#profileState','CA');assert p.input_value('#profileDistrict')==''
    assert not p.is_visible('#saveSetup');p.select_option('#profileDistrict','39')
    p.click('#saveSetup');assert p.is_visible('#practicePanel');p.close()
    for local,deny in [(True,False),(False,True)]:
        p=prepare(b,local=local,deny=deny);p.goto(origin);p.click('#welcomeContinue')
        p.click('[data-exam="2025"]');p.fill('#profileZip','99501');p.click('#lookupZip')
        p.get_by_role('button',name='Alaska · At-large').click();p.click('#saveSetup')
        assert p.is_visible('#practicePanel') and p.evaluate('setupReady()')
        if deny:assert 'session only' in p.inner_text('#practicePanel')
        p.close()
    # Visual coaching and ZIP form keyboard equivalence (both hosted/local paths).
    for year,local in [(2008,False),(2025,True)]:
        p=prepare(b,local=local); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.emulate_media(reduced_motion='reduce')
        p.goto(origin);p.click('#welcomeContinue')
        assert p.locator('#homeSetup [data-exam].setup-target').count()==2
        assert_target(p,'#homeSetup [data-exam]')
        assert p.locator('#homeGuide,#settingsGuide,.setup-guide').count()==0
        p.click('nav [data-nav=practicePanel]')
        assert p.locator('#homeSetup [data-exam].setup-pulse').count()==2
        assert p.locator('[data-exam="2008"]').evaluate("e=>getComputedStyle(e).animationName")=='none'
        # Direct Settings access shows the same first step, not location fields.
        p.evaluate("localStorage.setItem('readysetcitizen-setup-tips-v1','off')")
        p.reload();assert p.locator('#homeSetup [data-exam].setup-target').count()==2
        assert_target(p,'#homeSetup [data-exam]')
        p.click('nav [data-nav=settingsPanel]')
        assert p.is_visible('#settingsExamChooser') and not p.is_visible('#profileZip')
        assert not p.is_visible('#profileStateTrigger') and not p.is_visible('#saveSetup')
        assert ' '.join(p.locator('#locationSteps [aria-current=step]').inner_text().split())=='1 Choose test'
        assert_target(p,'#settingsExamChooser [data-settings-exam]')
        p.click('nav [data-nav=practicePanel]');assert p.is_visible('#settingsPanel')
        assert p.locator('#settingsExamChooser [data-settings-exam].setup-pulse').count()==2
        p.locator(f'[data-settings-exam="{year}"]').focus()
        p.keyboard.press('Enter')
        assert p.is_visible('#settingsPanel') and not p.is_visible('#settingsExamChooser')
        assert p.locator('#selectedTestText').inner_text()==f'{year} civics test'
        assert p.locator('#profileZip.setup-target').count()==1
        assert_target(p,'#profileZip')
        assert not p.is_visible('#stateField') and not p.is_visible('#districtField') and not p.is_visible('#saveSetup')
        p.click('nav [data-nav=aboutPanel]');assert p.is_visible('#aboutPanel')
        assert p.locator('.setup-target').count()==0
        assert p.locator('footer a[href="guides/"]').count()==0
        assert p.locator('#aboutPanel a[href="guides/"]').is_visible()
        assert p.locator('#aboutPanel .about-exams > div').count()==2
        about=p.inner_text('#aboutPanel')
        for phrase in ['100 study questions','128 study questions','6 correct answers out of 10','12 correct answers out of 20','not affiliated with USCIS','Sources']:
            assert phrase in about,phrase
        assert 'Cloudflare' not in about and p.locator('#aboutPanel .about-privacy').count()==0
        assert p.locator('#aboutPanel a[href="guides/privacy.html"]').is_visible()
        for width in [320,390,768,1200]:
            p.set_viewport_size({'width':width,'height':760})
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.click('nav [data-nav=settingsPanel]');assert p.is_visible('#settingsPanel')
        assert_target(p,'#profileZip')
        p.fill('#profileZip','123');p.locator('#profileZip').press('Enter')
        assert 'five' in p.inner_text('#zipStatus')
        p.fill('#profileZip','99501' if local else '01001')
        assert p.locator('#lookupZip.setup-target').count()==1
        assert_target(p,'#lookupZip')
        # A held Enter during delayed lookup or composing text must not launch another request.
        p.evaluate("""() => {
            window.lookupCalls=0;
            const original=zipCandidates;
            zipCandidates=async (z,signal)=>{
                window.lookupCalls++;
                await new Promise(resolve=>window.finishLookup=resolve);
                return original(z,signal);
            };
        }""")
        p.locator('#profileZip').dispatch_event('keydown',{'key':'Enter','isComposing':True,'cancelable':True})
        assert p.evaluate('window.lookupCalls')==0
        p.locator('#profileZip').press('Enter')
        assert p.evaluate('window.lookupCalls')==1
        p.locator('#profileZip').dispatch_event('keydown',{'key':'Enter','repeat':True,'cancelable':True})
        p.locator('#profileZip').press('Enter')
        assert p.evaluate('window.lookupCalls')==1
        assert p.is_disabled('#lookupZip') and 'Looking up' in p.inner_text('#zipStatus')
        assert p.locator('.setup-target').count()==0
        p.evaluate('window.finishLookup()')
        p.wait_for_selector('#zipChoices button')
        assert p.locator('#zipChoices.setup-target').count()==1
        assert_target(p,'#zipChoices')
        assert p.input_value('#profileState')=='' and not p.evaluate('setupReady()')
        assert not p.is_visible('#stateField') and not p.is_visible('#districtField') and not p.is_visible('#saveSetup')
        p.locator('#zipChoices button').first.click()
        assert p.locator('#saveSetup.setup-target').count()==1
        assert_target(p,'#saveSetup')
        assert p.is_visible('#selectedLocation') and not p.is_visible('#stateField') and not p.is_visible('#districtField')
        for width in [320,390,768,1200]:
            p.set_viewport_size({'width':width,'height':760})
            outlines=[]
            for _ in range(2):
                p.click('#themeToggle')
                assert_target(p,'#saveSetup')
                outlines.append(p.locator('#saveSetup').evaluate("e=>getComputedStyle(e).outlineColor"))
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert outlines[0]!=outlines[1]
        p.click('#saveSetup')
        assert p.evaluate('setupReady()') and p.locator('.setup-target').count()==0
        assert p.locator('#setupSpotlight,.setup-spotlight').count()==0
        p.reload();assert p.evaluate('setupReady()') and p.locator('.setup-target').count()==0
        assert p.locator('#setupSpotlight,.setup-spotlight').count()==0
        assert not errors,errors
        p.close()
    # Button and keyboard action, cancellation, failed lookup and manual fallback.
    p=prepare(b);p.goto(origin);p.click('#welcomeContinue');p.click('[data-exam="2008"]')
    p.fill('#profileZip','01001');p.click('#lookupZip')
    p.wait_for_selector('#zipChoices button')
    assert p.locator('#zipChoices button').count()==2
    p.evaluate("""() => {
        window.originalZipCandidates=zipCandidates;
        zipCandidates=(z,signal)=>z==='01001'
            ?new Promise(resolve=>window.releaseStale=()=>resolve([{state:'MA',district:'1'}]))
            :window.originalZipCandidates(z,signal);
    }""")
    p.click('#lookupZip');assert p.is_disabled('#lookupZip')
    p.fill('#profileZip','99501');p.locator('#profileZip').press('Enter')
    p.get_by_role('button',name='Alaska · At-large').wait_for()
    p.evaluate("async()=>{window.releaseStale();await Promise.resolve();await Promise.resolve()}")
    assert p.locator('#zipChoices button').count()==1
    assert p.get_by_role('button',name='Alaska · At-large').is_visible()
    p.evaluate("""() => {
        zipCandidates=(z,signal)=>new Promise((resolve,reject)=>{
            signal.addEventListener('abort',()=>reject(new Error('aborted')),{once:true});
        });
        window.originalTimeout=window.setTimeout;
        window.setTimeout=(fn,delay,...args)=>window.originalTimeout(fn,delay===12000?20:delay,...args);
    }""")
    p.fill('#profileZip','01001');p.locator('#profileZip').press('Enter')
    p.wait_for_function("document.querySelector('#zipStatus').textContent.includes('Request timed out')")
    assert not p.is_disabled('#lookupZip') and p.is_visible('#stateField') and not p.is_visible('#districtField')
    p.evaluate("()=>{zipCandidates=window.originalZipCandidates;window.setTimeout=window.originalTimeout}")
    p.fill('#profileZip','00000');p.locator('#profileZip').press('Enter')
    p.wait_for_function("document.querySelector('#zipStatus').textContent.includes('No matching')")
    assert p.locator('#profileStateTrigger.setup-target').count()==1
    assert_target(p,'#profileStateTrigger')
    # The dropdown and keyboard remain usable during setup guidance.
    p.click('#profileStateTrigger')
    p.locator('#profileStateMenu .select-search').fill('California')
    p.locator('#profileStateMenu .select-option').first.click()
    assert p.locator('#profileDistrictTrigger.setup-target').count()==1
    assert_target(p,'#profileDistrictTrigger')
    p.select_option('#profileDistrict','39')
    assert p.locator('#saveSetup.setup-target').count()==1
    p.click('#saveSetup');assert p.evaluate('setupReady()');p.close()
    b.close()
print('Onboarding: fresh, legacy, both exams, protected routes, progress, storage failure, local ZIP, ordered setup guidance, keyboard/form and mobile fixtures passed')
