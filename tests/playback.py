"""Exercise actual recorded playback and simulated system voices on the static site."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = browser.new_page()
    p.add_init_script("""
    if(!localStorage.getItem('readysetcitizen-setup-v1')) {
      localStorage.setItem('citizenship-exam-version','2008');
      localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
    }
    """)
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
    assert p.locator('#speechVoice optgroup[label="Natural voices"] option').all_text_contents()==['Heart','Michael','Bella']
    def choose(name):
        p.click('#speechVoiceTrigger')
        p.get_by_role('option',name=name).click()
    def playing(element,path):
        p.wait_for_function("""([id,path])=>{
            const a=document.getElementById(id);
            return a.currentSrc.includes(path)&&!a.paused&&a.currentTime>0;
        }""",arg=[element,path])
    assert p.input_value('#speechVoice')=='auto'
    p.evaluate("localStorage.setItem(speechPrefsKey,JSON.stringify({voice:'auto', rate:'0.85'}))")
    p.reload()
    assert p.input_value('#speechVoice')=='auto'
    assert p.input_value('#speechRate')=='0.85'
    p.click('#speechSettings summary')
    p.click('#previewVoice')
    playing('promptPlayer','audio/heart/preview.mp3')
    for mode in ['civics','cexam','all','exam','read']:
        p.evaluate("m=>{$('mode').value=m;start()}",mode)
        p.click('#slow')
        playing('promptPlayer','audio/heart/'+p.evaluate('deck[i].id')+'.mp3')
    p.evaluate("()=>{changeVersion(2025);saveSetup();$('mode').value='civics';start()}")
    p.click('#listen')
    playing('promptPlayer','audio/heart/'+p.evaluate('deck[i].id')+'.mp3')
    p.evaluate("()=>{libraryIncludeAnswers.checked=true;startLibrary([items.c101,items.c102])}")
    playing('libraryAudio','audio/heart/c101.mp3')
    p.evaluate('libraryAudio.currentTime=libraryAudio.duration-0.05')
    playing('libraryAudio','audio/heart/a101.mp3')
    assert p.evaluate('spoken.length')==0
    for q in ['c23','c129']:
        assert p.evaluate('''q=>{
            const x=items[q], prev=x.a, original=civicProfile.answers[23];
            civicProfile.answers[23]=x.a=['Mark Takano'];
            const match=recordedAnswerId(x);
            civicProfile.answers[23]=x.a=['Another Member'];
            const mismatch=recordedAnswerId(x);
            x.a=prev;
            civicProfile.answers[23]=original;
            return match==='a23' && mismatch===null;
        }''',q)
    for label,folder in [('Heart','audio/heart/'),('Michael','audio/michael/'),('Bella','audio/bella/'),('RMS','audio/rms/'),('Original','audio/')]:
        choose(label)
        p.click('#previewVoice')
        playing('promptPlayer',folder+'preview.mp3')
        p.click('#listen')
        playing('promptPlayer',folder+p.evaluate('deck[i].id')+'.mp3')
        p.evaluate("()=>{libraryIncludeAnswers.checked=true;listenLibrary(items.c1)}")
        playing('libraryAudio',folder+'c1.mp3')
        p.evaluate('libraryAudio.currentTime=libraryAudio.duration-0.05')
        playing('libraryAudio',folder+'a1.mp3')
    # Deliberately drop the requested voice. Verify the fallback is clearly identified.
    p.route('**/audio/heart/preview.mp3*', lambda route:route.abort())
    choose('Heart')
    p.click('#previewVoice')
    playing('promptPlayer','audio/preview.mp3')
    assert 'Heart recording unavailable' in p.inner_text('#voiceResult')
    p.unroute('**/audio/heart/preview.mp3*')
    for name in ['Amber','Ben']:
        choose(name)
        p.click('#previewVoice')
        p.click('#slow')
        p.evaluate("listenLibrary(items.c1)")
        assert p.evaluate('spoken.slice(-3)')==[name]*3
    p.reload()
    p.click('#listen')
    assert p.evaluate('spoken')==['Ben']
    for old, expected in [('Jenny','heart'), ('Guy','michael'), ('Aria','bella')]:
        actual=p.evaluate('''old=>{
            const prev=speechPrefs.voice;
            speechPrefs.voice='neural:en-US-'+old+'Neural';
            updateVoiceOptions();
            const selected=$('speechVoice').value;
            speechPrefs.voice=prev;
            updateVoiceOptions();
            return selected;
        }''',old)
        assert actual=='kokoro:'+expected
    p.goto(os.environ.get('TEST_URL','http://localhost:3000/')+'?voice=jenny#practicePanel')
    assert p.input_value('#speechVoice')=='kokoro:heart'
    p.click('#listen')
    playing('promptPlayer','audio/heart/'+p.evaluate('deck[i].id')+'.mp3')
    assert p.evaluate("JSON.parse(localStorage.getItem(speechPrefsKey)).voice.includes('Ben')")
    p.evaluate('''()=>{
        speechSynthesis.getVoices=()=>[{name:'Microsoft Davis Online (Natural)',voiceURI:'Davis',lang:'en-US'}];
        speechSynthesis.dispatchEvent(new Event('voiceschanged'));
    }''')
    p.click('#speechSettings summary')
    choose('Davis (device)')
    p.click('#previewVoice')
    assert p.evaluate('spoken')==['Microsoft Davis Online (Natural)']
    # No original pack may play a stale answer. Check the corrected fallback in Chromium.
    p.evaluate("""async () => {
        for(const [num,word] of [[100,'Juneteenth'],[177,'self-government'],[213,'not be judged'],[215,'Pentagon']]){
            const x=items['c'+num], src=bundledSrc(recordedAnswerId(x));
            if(!answerSpeech(x).includes(word)||src!=='audio/a'+num+'-uscis.wav')throw Error(src);
            const response=await fetch(src);
            const ctx=new OfflineAudioContext(1,1,16000);
            if(!response.ok||(await ctx.decodeAudioData(await response.arrayBuffer())).duration<5)throw Error(src);
        }
    }""")
    assert not errors,errors
    print('Recorded previews, prompts, library questions and answers, simulated voices and reload passed')
