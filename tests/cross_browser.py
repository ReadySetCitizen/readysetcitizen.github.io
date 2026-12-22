"""Core workflows in Chromium, Firefox or WebKit; isolated synthetic progress.

Linux WebKit is an engine check, not a test on Safari/iPhone hardware.
"""
import argparse
import os
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--engine', choices=['chromium', 'firefox', 'webkit'], default='chromium')
args = parser.parse_args()
with sync_playwright() as pw:
    engine = getattr(pw, args.engine)
    options = {'timeout': 30000}
    if args.engine == 'chromium':
        options['executable_path'] = '/usr/bin/chromium'
    b = engine.launch(**options)
    p = b.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.add_init_script("""if(window===window.top){
      localStorage.setItem('civicready-disclaimer-v1','yes');
      localStorage.setItem('citizenship-exam-version','2008');
      localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
    }""")
    # Simulate a browser with microphone capture but no Web Speech API, including Opera GX.
    p.add_init_script("""for(const key of ['SpeechRecognition','webkitSpeechRecognition']){
      Object.defineProperty(window,key,{value:undefined,configurable:true});
    }""")
    p.goto(os.environ.get('TEST_URL', 'http://localhost:3000/') + '#practicePanel')
    # No browser recognizer is needed for first Speak when local capture is supported.
    p.evaluate("()=>{changeVersion(2008);saveSetup();startNotebook(['c1']);showPage('practicePanel')}")
    if p.evaluate("!$('moonOption').hidden"):
        assert p.is_visible('#voiceSetup') and p.is_enabled('#micStart')
    # Exercise the original no-engine fallback in both banks.
    p.add_init_script("Object.defineProperty(window,'AudioWorkletNode',{value:undefined,configurable:true})")
    p.reload()
    stamp='2026-12-19T02:20:12.537041+00:00'
    assert p.evaluate("s=>cleanProfile({state:'CA',district:'39',zip:'92508',lastFetch:s,verified:{20:s}}).lastFetch",stamp)==stamp
    for year, ids in [(2008, ['c1','c2']), (2025, ['c101','c102'])]:
        p.evaluate("""([year,ids])=>{changeVersion(year);saveSetup();startNotebook(ids)}""", [year, ids])
        p.evaluate("showPage('questionsPanel')")
        assert p.locator('#bankList .bank-item').count()==(100 if year==2008 else 128)
        p.fill('#bankSearch','supreme law')
        assert p.locator('#bankList .bank-item').count()==1
        p.fill('#bankSearch','')
        p.evaluate("showPage('practicePanel')")
        assert p.is_hidden('#micStart') and p.is_hidden('#autoVoiceCheck')
        assert 'does not offer speech recognition' in p.inner_text('#micStatus')
        assert p.is_visible('#osDictation')
        p.fill('#answer','partial')
        p.click('#osDictation')
        assert p.evaluate("document.activeElement.id==='answer' && !checked && !voiceSession")
        assert p.input_value('#answer')=='partial'
        assert p.evaluate("$('answer').selectionStart===7 && $('answer').selectionEnd===7")
        p.fill('#answer', p.evaluate('deck[i].a[0]'))
        p.click('#check')
        assert p.evaluate('checked && lastOK')
        p.keyboard.press('Enter')
        assert p.evaluate('deck[i].id') == ids[1]
        # A trusted Listen click also handles browsers requiring another gesture.
        p.click('#listen')
        p.wait_for_function('!audioPlayer.paused && audioPlayer.currentTime>0', timeout=15000)
        p.fill('#answer', 'synthetic incorrect answer')
        p.click('#check')
        assert p.evaluate('checked && !lastOK')
        p.evaluate("showPage('notebook')")
        card = p.locator(f'.nb-card[data-question-id="{ids[1]}"]')
        card.locator('summary').click()
        p.wait_for_function("id=>document.querySelector('[data-question-id=\"'+id+'\"] .nb-attempt')", arg=ids[1])
    p.evaluate("startNotebook(['w1','w2'])")
    p.click('#listen')
    p.wait_for_function('!audioPlayer.paused && audioPlayer.currentTime>0', timeout=15000)
    p.fill('#answer', p.evaluate('deck[i].q'))
    p.click('#check');p.click('#next')
    assert p.evaluate("deck[i].id==='w2' && !checked")
    p.uncheck('#autoNarration');p.reload()
    assert not p.is_checked('#autoNarration')
    p.evaluate("showPage('homePanel')")
    p.focus('#skipStudy');p.keyboard.press('Enter')
    assert p.evaluate('document.activeElement.id') == 'homePanel'
    for width in [320, 390, 1200]:
        p.set_viewport_size({'width':width,'height':844})
        for _ in range(2):
            p.click('#themeToggle')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    expected = p.evaluate('Object.entries(records).map(([id,r])=>[id,r.attempts,r.misses,r.pending,r.history])')
    p.evaluate("showPage('progressPanel')")
    with p.expect_download() as download:
        p.click('#export')
    p.locator('#file').set_input_files(download.value.path())
    p.click('#confirmImport')
    assert p.evaluate('Object.entries(records).map(([id,r])=>[id,r.attempts,r.misses,r.pending,r.history])') == expected
    assert not errors, errors
    print(args.engine, b.version, 'both banks, narration/replay, writing, notebook, backup, keyboard and responsive themes passed')
    b.close()
