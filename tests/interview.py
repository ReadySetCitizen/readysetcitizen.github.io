"""Unified interview regression on a local build. Only synthetic speech and answers."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = os.environ.get('TEST_URL', 'http://localhost:3000/')
NAV = 'nav [data-nav=interviewPanel]'
BANK = json.loads(Path('interview/bank.json').read_text(encoding='utf8'))
MARKER = 'FictionalTranscript735'
MOCKS = """
window.spoken = [];
navigator.mediaDevices.getUserMedia=async ()=>({getAudioTracks:()=>[{
  stop(){window.trackStopped=true},addEventListener(){}
}]});
window.SpeechRecognition = class {
  start(){window.micStarts = (window.micStarts || 0)+1; window.rec = this; this.onstart?.()}
  stop(){this.onend?.()}
  abort(){this.aborted=true}
};
window.SpeechSynthesisUtterance = class {constructor(text){this.text=text}};
const voices = ['Amber','Ben'].map(name=>({name,lang:'en-US',voiceURI:'shared'}));
Object.defineProperty(window,'speechSynthesis',{value:Object.assign(new EventTarget(),{
  getVoices:()=>voices, cancel(){},
  speak(u){spoken.push(u);u.onstart?.();u.onend?.()}
})});
localStorage.setItem('uscis-natural-voice-v1',JSON.stringify({
  voice:'browser:'+JSON.stringify(['shared','Ben','en-US']),rate:'0.85'
}));
window.writes=[];
const save=Storage.prototype.setItem;
Storage.prototype.setItem=function(k,v){writes.push(k+v);save.call(this,k,v)};
"""


def setup(p, year):
    p.goto(URL+'#interviewPanel')
    p.click('#welcomeContinue')
    assert p.is_visible('#homePanel')
    p.click(f'[data-exam="{year}"]')
    p.click(NAV)
    assert p.is_visible('#settingsPanel')
    p.fill('#profileZip', '92508')
    p.select_option('#profileState', 'CA')
    p.select_option('#profileDistrict', '39')
    p.click('#saveSetup')
    p.wait_for_selector('#practicePanel')
    p.focus(NAV)
    p.keyboard.press('Enter')
    p.wait_for_selector('#ivStart')


def start(p, profile, length):
    p.select_option('#ivProfile', profile)
    p.select_option('#ivLength', length)
    p.focus('#ivStart')
    p.keyboard.press('Enter')
    p.wait_for_selector('#ivAnswer')
    assert p.get_attribute('#ivPrompt', 'data-id').startswith('greeting-')
    assert not p.is_visible('#ivFeedback') and not p.is_visible('#ivModel')
    assert p.locator('[id]').evaluate_all('(nodes)=>new Set(nodes.map(n=>n.id)).size===nodes.length')


def exercise_controls(p):
    assert p.evaluate('!window.rec && spoken.length===1')
    for width in (320, 390, 768, 1200):
        p.set_viewport_size({'width':width,'height':760})
        for _ in range(2):
            p.click('#themeToggle')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
    original = p.inner_text('#ivPrompt')
    p.click('#ivListen')
    p.click('#ivListen')
    p.click('#ivSlow')
    assert p.evaluate('''spoken.length===4 && spoken.every(u=>u.voice.name==='Ben') &&
                         spoken[0].rate===0.85 && spoken[3].rate<spoken[0].rate''')
    p.click('#ivRephrase')
    assert p.inner_text('#ivPrompt') != original
    p.click('#ivMic')
    p.evaluate("rec.onerror({error:'not-allowed'});rec.onend?.()")
    assert p.is_editable('#ivAnswer')
    p.click('#ivMic')
    p.evaluate("""()=>{
      if (!rec.interimResults || !rec.continuous) throw Error('Expected continuous capture');
      const part=(transcript,isFinal)=>Object.assign([{transcript}],{isFinal});
      rec.onresult({results:[part('I live',true)]});
      rec.onresult({results:[part('I live',true),part('in',false)]});
      rec.onresult({results:[part('I live',true),part('in Madison',true)]});
    }""")
    assert p.input_value('#ivAnswer') == 'I live in Madison'
    assert p.is_disabled('#ivConfirm')
    p.click('#ivFinish')
    assert p.is_enabled('#ivConfirm')
    p.click('#ivMic')
    p.evaluate("""text=>{
      rec.onresult({resultIndex:0,results:[Object.assign([{transcript:text,confidence:.2}],{isFinal:true})]});
      rec.onend?.()
    }""", MARKER)
    assert MARKER in p.input_value('#ivAnswer') and p.is_editable('#ivAnswer')
    p.fill('#ivAnswer', MARKER+'Edited')
    p.click('#ivConfirm')
    p.click('#ivRetry')
    p.fill('#ivAnswer', 'Previous edited text')
    p.click('#ivMic')
    p.evaluate("rec.onresult({results:[[{transcript:'Canceled words'}]]})")
    p.click('#ivCancel')
    assert p.input_value('#ivAnswer') == 'Previous edited text'
    p.click('#ivMic')
    p.evaluate('() => {window.late = rec.onresult.bind(rec)}')
    p.click('#ivExit')
    assert p.evaluate('rec.aborted')
    start(p, 'sample-a', 'short')
    p.evaluate("""text=>late({resultIndex:0,results:[Object.assign([{transcript:text}],{isFinal:true})]})""", MARKER)
    assert not p.input_value('#ivAnswer')
    p.fill('#ivAnswer', MARKER)
    p.click('#feedbackOpen')
    assert not p.input_value('#feedbackDialog textarea')
    p.keyboard.press('Escape')
    with p.expect_download() as download:
        p.evaluate("$('export').click()")
    assert MARKER not in download.value.path().read_text()
    assert not p.evaluate('m=>JSON.stringify([writes,localStorage,sessionStorage,spoken]).includes(m)', MARKER)
    p.click('nav [data-nav=homePanel]')
    p.go_back()
    p.wait_for_selector('#ivStart')
    start(p, 'sample-a', 'short')
    assert not p.input_value('#ivAnswer')
    p.fill('#ivAnswer', MARKER)
    p.reload()
    p.wait_for_selector('#ivStart')


def conversation(p):
    def say(text):
        p.fill('#ivAnswer', text)
        p.click('#ivConfirm')

    def skip_to(step):
        for _ in range(80):
            if p.get_attribute('#ivPrompt', 'data-id') == step:
                return
            p.click('#ivSkip')
        raise AssertionError(step)

    assert p.locator('#ivMode,#ivAuto').count() == 0
    mic_count = p.evaluate('window.micStarts')
    start(p,'sample-c','short')
    original = p.inner_text('#ivPrompt')
    say('What do you mean?')
    assert p.inner_text('#ivPrompt') != original
    say('Please slow down')
    assert p.evaluate('spoken.at(-1).rate < .85')
    before = p.evaluate('spoken.length')
    p.fill('#ivAnswer', 'Purple refrigerator')
    assert p.evaluate('spoken.length') == before
    say('Purple refrigerator')
    assert 'suggested responses' in p.inner_text('#ivFeedback')
    assert 'fine, thank you' in p.evaluate('spoken.at(-1).text')
    p.click('#ivRetry')
    say("I'm a little nervous")
    assert 'Good response' in p.inner_text('#ivFeedback')
    p.click('#ivNext')
    skip_to('oath-01')
    assert not p.is_visible('#ivRephrase')
    oath = p.inner_text('#ivPrompt')
    say('What do you mean?')
    assert p.evaluate('spoken.at(-1).text') == oath, (p.evaluate('spoken.at(-1).text'),oath)
    for text in ['Yes', 'No', 'Yes I do not']:
        say(text)
        assert p.is_disabled('#ivNext')
        assert 'fictional practice' in p.inner_text('#ivFeedback')
        p.click('#ivRetry')
    say('Yes, I do.')
    assert p.is_enabled('#ivNext')
    p.click('#ivNext')
    skip_to('identity-01')
    say('My name is '+BANK['profiles'][2]['name'].split()[0])
    assert 'Good response' in p.inner_text('#ivFeedback')
    p.click('#ivNext')
    skip_to('identity-07')
    say('Yes, I have.')
    p.click('#ivNext')
    assert p.get_attribute('#ivPrompt','data-id') == 'identity-08'
    skip_to('travel-01')
    say('No')
    p.click('#ivNext')
    assert p.get_attribute('#ivPrompt','data-id') == 'family-01'
    skip_to('eligibility_language-05')
    say('Following the law')
    assert 'Good response' in p.inner_text('#ivFeedback')
    p.click('#ivNext')
    assert p.get_attribute('#ivPrompt','data-id') == 'clarification-02'
    skip_to('closing-02')
    say('Thank you')
    p.click('#ivNext')
    assert p.is_visible('#ivSummary')
    assert p.evaluate('window.micStarts') == mic_count
    p.click('#ivExit')
    assert not p.evaluate('m=>JSON.stringify([writes,localStorage,sessionStorage,spoken]).includes(m)', MARKER)


def fallbacks(p):
    p.evaluate('spoken.length=0')
    p.evaluate("""()=>{document.querySelector('#speechVoice').value='auto';window.Audio=class{pause(){} play(){return Promise.reject(Error('autoplay denied'))}}}""")
    start(p,'sample-a','short');p.wait_for_function('spoken.length===1')
    assert 'Good morning' in p.evaluate('spoken[0].text')
    p.evaluate('window.SpeechSynthesisUtterance=undefined');p.click('#ivListen');assert 'Audio unavailable' in p.inner_text('#ivStatus')
    p.fill('#ivAnswer',"I'm fine, thank you.");p.click('#ivConfirm');assert 'Good response' in p.inner_text('#ivFeedback')
    p.click('#ivRetry');p.click('#ivMic');p.evaluate('()=>{window.oldEnd=rec.onend;window.oldResult=rec.onresult;window.oldError=rec.onerror}');p.click('#ivCancel')
    p.click('#ivSkip');p.evaluate("oldEnd();oldError({error:'network'});oldResult({results:[[{transcript:'late'}]]})")
    assert p.input_value('#ivAnswer')==''


def recordings(p):
    p.evaluate("""() => {
        const Player = window.Audio;
        window.Audio = class extends Player {
            constructor(url){super(url); window.currentClip = this}
        };
    }""")
    for name in ['Jenny','Guy','Aria']:
        choice = 'auto' if name=='Jenny' else 'neural:en-US-'+name+'Neural'
        p.evaluate("v=>{document.querySelector('#speechVoice').value=v}", choice)
        p.click('#ivListen')
        p.wait_for_function("""name=>currentClip.currentSrc.includes('/'+name+'/greeting-01.mp3')
                            && !currentClip.paused && currentClip.currentTime>0""",arg=name.lower())
        p.click('#ivStop')
        assert p.evaluate('currentClip.paused')


def complete(p, profile, length, year):
    before = p.evaluate('JSON.stringify([records,deck.map(x=>x.id),i])')
    start(p, profile['id'], length)
    if profile['id'] == 'sample-c':
        assert not p.is_visible('#ivMic')
        recordings(p)
    order = []
    while not p.is_visible('#ivSummary'):
        step = p.get_attribute('#ivPrompt', 'data-id')
        order.append(step)
        assert len(order) <= 100, order
        if step in ('reading', 'writing') and length == 'short':
            if step == 'writing':
                assert not p.is_visible('#ivHelp')
                text = p.evaluate('spoken.at(-1).text')
            else:
                text = p.inner_text('#ivPrompt')
            p.fill('#ivAnswer', text)
            p.click('#ivConfirm')
            if step == 'reading':
                p.select_option('#ivRead','Comfortable')
            else:
                assert 'Sentence matched' in p.inner_text('#ivFeedback')
            p.click('#ivNext')
        elif step == 'civics' or step == 'identity-01':
            p.fill('#ivAnswer', profile['name'] if step == 'identity-01' else MARKER)
            p.click('#ivConfirm')
            p.click('#ivNext')
        else:
            p.click('#ivSkip')
    if length == 'short':
        assert 'Comfortable' in p.inner_text('#interviewPanel')
    assert order[-1].startswith('closing-')
    assert order.index('civics') < order.index('reading') < order.index('writing')
    assert any(s.startswith('oath-') for s in order)
    assert 'identity-01' in order
    if length == 'full':
        assert order.count('civics') == (5 if year == 2008 else 9), order
        for prompt in BANK['prompts']:
            condition = prompt.get('condition')
            if condition and profile[condition['field']] != condition['equals']:
                assert prompt['id'] not in order
    assert p.evaluate('JSON.stringify([records,deck.map(x=>x.id),i])') == before
    assert MARKER not in p.inner_text('#interviewPanel')
    return order


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    errors, observed = [], []
    for year, profile in zip((2008, 2025, 2008), BANK['profiles']):
        page = browser.new_page()
        page.set_default_timeout(7000)
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('console', lambda message: observed.append(message.text))
        page.on('request', lambda r: observed.append(r.url + (r.post_data or '')))
        if profile['id'] == 'sample-c':
            page.add_init_script("""window.SpeechRecognition=window.webkitSpeechRecognition=undefined;
                Storage.prototype.setItem=()=>{throw Error('storage denied')}""")
        else:
            page.add_init_script(MOCKS)
        setup(page, year)
        if profile['id'] == 'sample-a':
            start(page, profile['id'], 'short')
            exercise_controls(page)
            conversation(page)
            fallbacks(page)
            page.reload()
            page.wait_for_selector('#ivStart')
            short = complete(page, profile, 'short', year)
            page.reload()
            page.wait_for_selector('#ivStart')
        full = complete(page, profile, 'full', year)
        assert len(short) < len(full)
        assert not page.evaluate('m=>JSON.stringify([window.writes,localStorage,sessionStorage]).includes(m)', MARKER)
        page.close()
    browser.close()
    assert not errors, errors
    assert all(MARKER not in item for item in observed)
print('Unified interview profiles, setup, both exams, privacy, simulated speech and navigation passed')
