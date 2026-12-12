"""Exercise actual recorded playback and simulated system voices on the static site."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = browser.new_page()
    errors = []
    p.on('pageerror',lambda ex:errors.append(str(ex)))
    p.set_default_timeout(7000)
    p.add_init_script("""
    window.spoken=[];
    const voices=['Amber','Ben'].map(name=>({name,lang:'en-US',voiceURI:'shared'}));
    Object.defineProperty(window,'speechSynthesis',{value:Object.assign(new EventTarget(),{
       getVoices:()=>voices, cancel(){}, speak(u){spoken.push(u.voice.name);u.onstart();u.onend()}
    })});
    window.SpeechSynthesisUtterance=class {constructor(text){this.text=text}};
    """)
    p.goto(os.environ.get('TEST_URL','http://localhost:3000/')+'#practicePanel')
    p.click('#welcomeContinue')
    p.click('#speechSettings summary')
    assert not p.locator('#speechVoice option[value^="neural:"]').count()
    def choose(name):
        p.click('#speechVoiceTrigger')
        p.get_by_role('option',name=name).click()
    def playing(element,path):
        p.wait_for_function("""([id,path])=>{
            const a=document.getElementById(id);
            return a.currentSrc.includes(path)&&!a.paused&&a.currentTime>0;
        }""",arg=[element,path])
    for label,folder in [('Original','audio/'),('RMS','audio/rms/'),('Original','audio/')]:
        choose(label)
        p.click('#previewVoice')
        playing('promptPlayer',folder+'preview.mp3')
        p.click('#listen')
        playing('promptPlayer',folder+p.evaluate('deck[i].id')+'.mp3')
        p.evaluate("()=>{libraryIncludeAnswers.checked=true;listenLibrary(items.c1)}")
        playing('libraryAudio',folder+'c1.mp3')
        p.evaluate('libraryAudio.currentTime=libraryAudio.duration-0.05')
        playing('libraryAudio',folder+'a1.mp3')
    for name in ['Amber','Ben']:
        choose(name)
        p.click('#previewVoice')
        p.click('#slow')
        p.evaluate("listenLibrary(items.c1)")
        assert p.evaluate('spoken.slice(-3)')==[name]*3
    p.reload()
    p.click('#listen')
    assert p.evaluate('spoken')==['Ben']
    assert not errors,errors
    print('Recorded previews, prompts, library questions and answers, simulated voices and reload passed')
