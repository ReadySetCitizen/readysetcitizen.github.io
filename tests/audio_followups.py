"""Next narration, bounded preparation and cancellation with synthetic progress.

Actual media decoding is also checked by playback.py and audio_latency.py.
Microphone and device speech callbacks here are simulated; no personal audio.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

source = Path('index.html').read_text().replace('<head>', '<head><meta name="static-site">')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = browser.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.add_init_script("""if(window===window.top){
      localStorage.setItem('citizenship-exam-version','2008');
      localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
      localStorage.setItem('rsc-moonshine-enabled','browser');
      window.SpeechRecognition=class {start(){this.onstart?.()}stop(){this.onend?.()}abort(){}};
      window.deviceSpeech=[];
      Object.defineProperty(window,'speechSynthesis',{value:Object.assign(new EventTarget(),{
        getVoices:()=>[{name:'Test English',voiceURI:'test',lang:'en-US'}],cancel(){},
        speak(u){deviceSpeech.push({text:u.text,rate:u.rate});u.onstart?.();u.onend?.()}
      })});
      window.SpeechSynthesisUtterance=class {constructor(text){this.text=text}};
    }""")
    p.route('**/', lambda r: r.fulfill(body=source, content_type='text/html'))
    p.goto(os.environ.get('TEST_URL', 'http://localhost:3000/') + '#practicePanel')
    p.click('#welcomeContinue')
    p.evaluate("""()=>{
      window.calls=[];window.actualSpeak=speak;
      speak=(...args)=>{calls.push({id:deck[i]?.id,preview:!!args[1]});return actualSpeak(...args)};
    }""")

    def count():
        return p.evaluate('calls.length')

    def session(year=2008, mode='civics', ids=None):
        if ids and ids[0].startswith('w') and mode == 'civics':
            mode = 'all'
        ids = ids or (['c101', 'c102', 'c103'] if year == 2025 else ['c1', 'c2', 'c3'])
        p.evaluate("""([year,selectedMode,ids])=>{
          changeVersion(year);saveSetup();startNotebook(ids);
          customSession=false;mode=selectedMode;$('mode').value=selectedMode;render();
        }""", [year, mode, ids])

    def advance(correct=False):
        p.evaluate("ok=>saveGrade(ok,'synthetic fixture')", correct)
        p.click('#next')

    assert p.is_checked('#autoNarration')
    for year in [2008, 2025]:
        for mode, ids in [('civics', None), ('cm', None), ('cexam', None),
                          ('all', ['w1', 'w2', 'w3']), ('wm', ['w1', 'w2', 'w3']),
                          ('exam', ['w1', 'w2', 'w3']), ('read', ['r1', 'r2', 'r3'])]:
            before = count()
            session(year, mode, ids)
            assert count() == before  # No narration on start/settings/render.
            advance()
            assert count() == before + (mode != 'read')
            assert p.evaluate('i==1 && !checked && !voiceSession')
            p.evaluate("$('next').click()")  # A duplicate click cannot narrate twice.
            assert count() == before + (mode != 'read')
    # Custom notebook order, keyboard Next, manual replay and chosen speed.
    p.evaluate("()=>{startNotebook(['w3','w1','w2']);$('speechRate').value='0.85'}")
    before = count()
    p.evaluate("saveGrade(false,'fixture')")
    p.keyboard.press('Enter')
    assert count() == before + 1 and p.evaluate('deck[i].id') == 'w1'
    assert abs(p.evaluate('audioPlayer.playbackRate') - .85) < .001
    p.click('#listen');p.click('#slow')
    assert count() == before + 3
    assert abs(p.evaluate('audioPlayer.playbackRate') - .85 * .78) < .001
    p.evaluate('render()')
    assert count() == before + 3
    # Mixed notebook sessions switch kinds without narrating a reading prompt.
    p.evaluate("startNotebook(['w1','r1','c101'])")
    before=count();advance()
    assert count()==before and p.evaluate("kind()==='r'")
    advance()
    assert count()==before+1 and p.evaluate("kind()==='c'")
    # Completion and an early mock pass do not narrate another item.
    session(ids=['c1'])
    before = count();advance()
    assert p.evaluate('done') and count() == before
    session(mode='exam', ids=['w1', 'w2', 'w3'])
    before = count();advance(True)
    assert p.evaluate('done') and count() == before
    # Unavailable current answers: skip is ungraded and silent for an unavailable target.
    p.evaluate("()=>{civicProfile.answers[23]=[];applyCivicProfile();startNotebook(['c1','c23','c2'])}")
    before = count();advance()
    assert count() == before and not p.is_hidden('#unavailableAnswer')
    attempts = p.evaluate('records.c23?.attempts||0')
    p.click('#next')
    assert count() == before + 1 and p.evaluate('deck[i].id') == 'c2'
    assert p.evaluate('records.c23?.attempts||0') == attempts
    # Device voices narrate the prompt, never the accepted answer.
    session()
    p.evaluate("()=>{$('speechVoice').value=browserVoiceId(browserVoices()[0]);$('speechVoice').dispatchEvent(new Event('change'))}")
    advance()
    assert p.evaluate('deviceSpeech.at(-1).text===deck[i].q')
    # Persist the opt-out across reload and retain manual Listen.
    p.uncheck('#autoNarration')
    p.reload()
    assert not p.is_checked('#autoNarration')
    p.evaluate("""()=>{window.calls=[];window.actualSpeak=speak;
      speak=(...args)=>{calls.push(deck[i]?.id);return actualSpeak(...args)};
    }""")
    session();advance()
    assert count() == 0
    p.click('#listen')
    assert count() == 1
    p.check('#autoNarration')
    # Autoplay denial keeps native controls and a usable explanation.
    session(ids=['w1', 'w2'])
    p.evaluate("""()=>{
      window.realPlay=HTMLMediaElement.prototype.play;
      HTMLMediaElement.prototype.play=function(){return Promise.reject(new DOMException('blocked','NotAllowedError'))};
      $('speechVoice').value='auto';
    }""")
    advance()
    p.wait_for_function("audioStatus.textContent.includes('press ▶')")
    assert p.is_visible('#playerWrap') and not p.evaluate('checked')
    p.evaluate('()=>{HTMLMediaElement.prototype.play=realPlay}')
    # Prepared clip stays bounded to current/next and old voice URLs are revoked.
    session(ids=['w1', 'w2', 'w3', 'w4', 'w5'])
    p.wait_for_function('readyBundled.has(bundledSrc("w2"))')
    for _ in range(3):
        advance()
        assert p.evaluate('readyBundled.size<=2')
        p.wait_for_function('readyBundled.has(bundledSrc(deck[i+1].id))')
    p.evaluate("()=>{window.oldClips=[...readyBundled.values()];$('speechVoice').value='offline';$('speechVoice').dispatchEvent(new Event('change'))}")
    assert p.evaluate('![...readyBundled.values()].some(url=>oldClips.includes(url))')
    # Capture ignores cancellation to simulate a very late cache response.
    p.evaluate("""()=>{
      stopPlayback();window.nativeFetch=fetch;
      window.fetch=(url,options)=>String(url).includes('audio/jenny/w2.mp3')?
        new Promise(resolve=>{window.lateAudio=resolve;window.preparationSignal=options.signal}):nativeFetch(url,options);
      $('speechVoice').value='auto';startNotebook(['w1','w2']);
    }""")
    p.wait_for_function('!!window.lateAudio')
    p.evaluate("showPage('homePanel')")
    p.evaluate("lateAudio(new Response(new Blob([new Uint8Array(256)])))")
    p.wait_for_timeout(50)
    assert p.evaluate('preparationSignal.aborted && !readyBundled.has(bundledSrc("w2"))')
    assert p.evaluate('audioPlayer.paused')
    p.evaluate('()=>{window.fetch=nativeFetch}')
    # Starting speech cancels playback and pending preparation before capture.
    session()
    p.evaluate("()=>{captureInput=async()=>null;startVoiceMeter=()=>{};speak()}")
    p.click('#micStart')
    assert p.evaluate('!!voiceSession && audioPlayer.paused && !bundledController && !warmController')
    assert p.is_disabled('#listen') and p.is_hidden('#playerWrap')
    p.click('#micCancel')
    assert not p.evaluate('voiceSession')
    # A mic test also stops playback while permission is pending.
    p.evaluate("()=>{navigator.mediaDevices.getUserMedia=()=>new Promise(()=>{});speak()}")
    p.evaluate("$('micTest').click()")
    assert p.evaluate('!!micProbe && audioPlayer.paused') and p.is_disabled('#listen')
    p.evaluate('listenLibrary(items.c1)')
    assert p.evaluate('libraryAudio.paused')
    assert 'Stop the microphone test' in p.inner_text('#libraryIntro')
    p.evaluate('()=>{stopProbe();micButtons()}')
    for width in [320, 390, 768, 1200]:
        p.set_viewport_size({'width': width, 'height': 760})
        for _ in range(2):
            p.click('#themeToggle')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    # Real local-edition branch: no static-site marker. An unresponsive neural
    # service must not delay normal Listen; Test voice is still an explicit request.
    local = browser.new_page()
    local.on('pageerror', lambda e: errors.append(str(e)))
    local.route('**/', lambda r: r.fulfill(body=Path('index.html').read_text(), content_type='text/html'))
    local.route('**/api/speech/status', lambda r: r.fulfill(json={'app':'9.4','available':True,'bundled':True}))
    local.add_init_script("""if(window===window.top){
      localStorage.setItem('citizenship-exam-version','2008');
      localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
      const native=window.fetch;
      window.fetch=(url,options)=>String(url).startsWith('/api/speech?')?
        new Promise((resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new DOMException('cancelled','AbortError')))):
        native(url,options);
    }""")
    local.goto(os.environ.get('TEST_URL', 'http://localhost:3000/') + '#practicePanel')
    local.click('#welcomeContinue')
    local.wait_for_function('neuralReady && !hosted')
    local.evaluate("startNotebook(['w1','w2'])")
    local.click('#listen')
    local.wait_for_function("!audioPlayer.paused && audioPlayer.currentTime>0", timeout=3000)
    assert local.evaluate("!activeRequest && audioPlayer.getAttribute('src').includes('audio/jenny/w1.mp3')")
    local.evaluate("$('previewVoice').click()")
    assert local.evaluate('!!activeRequest')
    local.evaluate('stopPlayback()')
    assert local.evaluate('!activeRequest && audioPlayer.paused')
    # A local installation missing both recordings retains neural as a last resort.
    local.route('**/audio/jenny/w3.mp3*',lambda r:r.abort())
    local.route('**/audio/w3.mp3*',lambda r:r.abort())
    local.evaluate("startNotebook(['w3','w4'])")
    local.click('#listen')
    local.wait_for_function('!!activeRequest')
    local.evaluate('stopPlayback()')
    assert local.evaluate('!activeRequest && audioPlayer.paused')
    assert not errors, errors
    browser.close()
print('Next narration: both banks/modes, keyboard, opt-out, replay, denial, bounded cache, stale work, completion and mic exclusion passed')
