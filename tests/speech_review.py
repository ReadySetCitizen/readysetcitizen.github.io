"""Synthetic Web Speech events and review behavior, no microphone or network."""
from pathlib import Path
import runpy
trial=runpy.run_path('tools/speech_page.py')['render']()
from playwright.sync_api import sync_playwright
source=Path('index.html').read_text(encoding='utf-8').replace('<head>', '<head><meta name="static-site">')
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page()
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script("""window.SpeechRecognition=class {
      constructor(){window.recognizer=this}
      start(){this.onstart?.()}
      stop(){this.onend?.()}
      abort(){}
    };""")
    p.route('**/*',lambda r:r.fulfill(body=trial if "/speech-check.html" in r.request.url else source,content_type='text/html') if r.request.is_navigation_request() else r.abort())
    p.goto('https://study.test/')
    p.click('#welcomeContinue')
    p.evaluate("()=>{changeVersion(2008);$('profileZip').value='92508';selectState('CA',false);selectDistrict('39');saveSetup()}")
    assert p.input_value('#voicePause')=='2'
    assert p.locator('#voicePause option').evaluate_all("els=>els.map(e=>e.value)")==['1','2','4','5','8']
    # This fixture blocks all assets. First Speak must fail locally until the user opts in.
    p.evaluate("startNotebook(['c7'])")
    assert p.is_visible('#voiceSetup')
    p.click('#micStart')
    p.wait_for_function('moonFailed && !moonLoading')
    assert not p.evaluate('window.recognizer || voiceSession')
    assert p.is_editable('#answer')
    p.click('#moonBrowser')
    assert p.evaluate("localStorage.getItem(moonKey)==='browser'")
    # Preserve supported explicit preferences, including disabled auto-check;
    # migrate a removed twelve-second selection to the nearest supported pause.
    for old,expected in [('5','5'),('8','8'),('12','8')]:
        p.evaluate("pause=>localStorage.setItem('citizenship-auto-voice-v1',JSON.stringify({auto:false,pause}))",old)
        p.reload()
        assert p.input_value('#voicePause')==expected and p.is_disabled('#voicePause')
        assert not p.is_checked('#autoVoiceCheck')
    p.evaluate("localStorage.removeItem('citizenship-auto-voice-v1')")
    p.reload()
    assert p.input_value('#voicePause')=='2' and p.is_checked('#autoVoiceCheck')
    assert p.evaluate("!firstSpeak && !restoreMoon")
    # Manual fixture sessions avoid real microphone monitoring; feed actual recognition callbacks.
    def begin(q,previous=''):
        p.evaluate("""([q,previous])=>{
          changeVersion(q.startsWith('c1')&&Number(q.slice(1))>100?2025:2008);
          saveSetup();startNotebook([q]);$('answer').value=previous;
          voiceSession={question:q,previous,committed:'',final:'',interim:'',auto:true,pause:5000,restarts:0,lastActivity:performance.now(),stopping:false,ready:false};
          // Match startVoice: activate recording controls before opening recognition.
          micButtons();
          openRecognition(voiceSession);
        }""",[q,previous])
        assert p.evaluate('recognizer.maxAlternatives')==1
    def result(parts):
        p.evaluate("""parts=>{
          const results=parts.map(([final,variants])=>Object.assign(variants.map(([transcript,confidence])=>({transcript,confidence})),{isFinal:final}));
          recognizer.onresult({results,resultIndex:0});
        }""",parts)
    def finish():
        p.evaluate('requestVoiceStop(voiceSession,true)')
    def reviewed():
        assert not p.evaluate('checked')
        assert not p.evaluate('voiceSession')
        assert 'No grade was saved' in p.inner_text('#micStatus') or 'before checking' in p.inner_text('#micStatus')
    def attempts():
        return p.evaluate('Object.values(records).reduce((n,r)=>n+r.attempts,0)')
    def timed(q,parts,ok,previous=''):
        before=attempts()
        begin(q,previous)
        result(parts)
        # Exercise the real quiet countdown, without clicking Check or Finish.
        p.evaluate("()=>{voiceSession.pause=180;runQuietClock(voiceSession)}")
        p.wait_for_function('!voiceSession',timeout=3000)
        uncertain=not ok or bool(previous) or any(not final or (variants[0][1]>0 and variants[0][1]<.6) for final,variants in parts)
        if uncertain:
            assert not p.evaluate('checked') and attempts()==before
            assert 'No grade was saved' in p.inner_text('#micStatus')
            p.click('#check')
        assert p.evaluate('lastOK') == ok and attempts()==before+1
        p.evaluate('()=>{recognizer.onend();recognizer.onresult({results:[]})}')
        assert attempts()==before+1
    # Blank replacement events must never erase the last draft or grade it.
    for q in ('c39','c153'):
        before=attempts();begin(q)
        assert p.evaluate('recognizer.continuous===false')
        result([[False,[['nine',0]]]])
        result([])
        p.evaluate('()=>{voiceSession.pause=180;recognizer.onend()}')
        p.wait_for_function('!voiceSession',timeout=3000)
        assert p.input_value('#answer')=='nine'
        assert not p.evaluate('checked') and attempts()==before
        begin(q)
        result([[True,[['9',.97]]]])
        p.evaluate('()=>{voiceSession.pause=180;recognizer.onend()}')
        p.wait_for_function('!voiceSession',timeout=3000)
        assert p.evaluate('checked&&lastOK') and attempts()==before+1
    before=attempts();begin('c39')
    p.evaluate('()=>{voiceSession.heardSound=true;recognizer.onend()}')
    assert p.input_value('#answer')=='' and attempts()==before
    assert not p.evaluate('checked')
    # A browser may deliver its first result only after stop().
    for via_meter in [True,False]:
        begin('c26')
        p.evaluate("""viaMeter=>{
          voiceSession.pause=180;
          recognizer.onstart();
          recognizer.stop=()=>{
            const row=Object.assign([{transcript:'four',confidence:.95}],{isFinal:true});
            recognizer.onresult({results:[row]});recognizer.onend();
          };
          if(viaMeter)voiceSession.heardSound=true;
          else recognizer.onspeechend();
          runQuietClock(voiceSession);
        }""",via_meter)
        p.wait_for_function('!voiceSession',timeout=3000)
        assert p.evaluate("checked && lastOK && $('answer').value==='four'")
    for q,word in [('c26','4'),('c26','four years'),('c19','six'),('c22','two'),('c39','nine')]:
        timed(q,[[True,[[word,.95]]]],True)
    timed('c26',[[True,[['five',.95]]]],False)
    # Continuation before the quiet pause replaces the partial result.
    begin('c26')
    p.evaluate("()=>{voiceSession.pause=500;recognizer.onstart();recognizer.onspeechend();runQuietClock(voiceSession)}")
    result([[False,[['four',.9]]]])
    p.wait_for_timeout(150)
    result([[True,[['four years',.95]]]])
    p.wait_for_function('!voiceSession',timeout=3000)
    assert p.evaluate("checked && lastOK && $('answer').value==='four years'")
    for q,good,bad in [('c7','twenty seven','twenty eight'),('c107','twenty seven','twenty eight')]:
        timed(q,[[True,[[good,.91]]]],True)
        timed(q,[[True,[[bad,.99]]]],False)
        assert p.input_value('#answer')==bad
        timed(q,[[True,[[good,.31]]]],True)
        timed(q,[[True,[[good,.95],[bad,.70]]]],True)
        assert p.input_value('#answer')==good
        timed(q,[[True,[[good,.95],['27',.7]]]],True)
        timed(q,[[True,[[bad,0]]]],False)
        timed(q,[[False,[[good,.99]]]],True)
        timed(q,[[True,[['seven',.99]]]],True,previous='twenty')
        before=attempts();begin(q);p.evaluate('recognizer.onnomatch()');reviewed();assert attempts()==before
        begin(q,good);finish()
        assert not p.evaluate('checked || voiceSession') and attempts()==before
        begin(q);result([[True,[[good,.9]]]])
        p.evaluate("recognizer.onerror({error:'network'})")
        assert not p.evaluate('checked || voiceSession') and attempts()==before
    timed('c9',[[True,[['life',.95],['light',.7]]],[True,[['and liberty',.95]]]],True)
    timed('c106',[[True,[['What does the Bill of Rights protect?',.98]]]],False)
    timed('c106',[[True,[['The Bill of Rights protects basic rights',.98]]]],True)
    # Retain the first segment across a recognition restart.
    before=attempts();begin('c9');result([[True,[['life',.95],['light',.7]]]])
    p.evaluate("()=>{recognizer.onend();clearTimeout(voiceSession.restartTimer);openRecognition(voiceSession)}")
    result([[True,[['and liberty',.95]]]]);finish()
    assert attempts()==before+1 and p.input_value('#answer')=='life and liberty'
    assert p.evaluate('checked&&lastOK')
    # Even if a browser returns a correct alternative, only the first transcript counts.
    timed('c7',[[True,[['twenty heaven',.88],['twenty seven',.74]]]],False)
    before=attempts()
    assert p.input_value('#answer')=='twenty heaven' and p.evaluate('records.c7.pending')
    assert not p.locator('#voiceCorrections, #heardChoices').count()
    assert not p.get_by_text('Misheard?',exact=False).count()
    p.click('#override')
    assert p.evaluate('lastOK && !records.c7.pending') and attempts()==before
    # Some browsers end the session while the last words are still provisional.
    begin('c7');result([[False,[['twenty seven',0]]]])
    p.evaluate("()=>{voiceSession.pause=180;recognizer.onend()}")
    p.wait_for_function('!voiceSession',timeout=3000)
    assert not p.evaluate('checked') and attempts()==before
    p.click('#check')
    assert p.evaluate('checked && lastOK')
    assert attempts()==before+1
    # A quiet, low-confidence answer must not leave the timer at zero.
    before=attempts();begin('c7');result([[True,[['twenty seven',.5]]]])
    p.evaluate("()=>{voiceSession.pause=180;runQuietClock(voiceSession)}")
    p.wait_for_function('!voiceSession',timeout=3000)
    assert not p.evaluate('checked') and attempts()==before
    p.click('#check')
    assert p.evaluate('checked && lastOK')
    assert attempts()==before+1
    # A low-confidence finalized segment stays uncertain across browser restarts.
    before=attempts();begin('c9');result([[True,[['life',.3]]]])
    p.evaluate("()=>{recognizer.onend();clearTimeout(voiceSession.restartTimer);openRecognition(voiceSession)}")
    result([[True,[['and liberty',.95]]]]);finish()
    assert not p.evaluate('checked || voiceSession') and attempts()==before
    assert p.input_value('#answer')=='life and liberty'
    # Web Speech sends cumulative result arrays; repeated callbacks must replace,
    # rather than append, finalized words. Genuine repeated numbers stay visible.
    for text in ['two two','9 9','6 6','four four','to to','99','445']:
        before=attempts();begin('c7')
        result([[True,[[text,.99]]]]);result([[True,[[text,.99]]]])
        assert p.input_value('#answer')==text
        finish()
        assert not p.evaluate('checked || voiceSession') and attempts()==before
    # Revisions of a provisional transcript replace it, never duplicate it.
    begin('c7');result([[False,[['twenty',0]]]])
    result([[True,[['twenty seven',.95]]]])
    finish()
    assert p.evaluate('checked && lastOK')
    # Cancel and late callbacks cannot write progress.
    before=attempts();begin('c7');result([[True,[['twenty seven',.95]]]])
    assert p.locator('#micCancel').is_enabled()
    p.evaluate('window.canceledRecognizer=recognizer')
    p.click('#micCancel')
    assert not p.evaluate('checked||voiceSession') and attempts()==before
    assert p.input_value('#answer')==''
    assert 'Recording canceled' in p.inner_text('#micStatus')
    p.evaluate('()=>{canceledRecognizer.onend();canceledRecognizer.onresult({results:[]})}')
    assert not p.evaluate('checked||voiceSession') and attempts()==before
    # Manual mode keeps the transcript editable without offering alternative guesses.
    begin('c7');result([[True,[['twenty heaven',.88],['twenty seven',.74]]]])
    p.evaluate('requestVoiceStop(voiceSession,false)')
    assert not p.evaluate('checked || voiceSession')
    assert p.input_value('#answer')=='twenty heaven' and p.is_visible('#retrySpeech')
    p.fill('#answer','twenty seven')
    assert p.is_hidden('#retrySpeech')
    # Quiet speech can still be transcribed after the meter stops seeing loud samples.
    begin('c7')
    p.evaluate("Object.assign(voiceSession,{monitor:true,heardSound:true,lastActivity:1})")
    result([[False,[['twenty',0]]]])
    assert p.evaluate('voiceSession.lastActivity>1')
    result([[True,[['twenty heaven',.8]]]])
    p.evaluate('requestVoiceStop(voiceSession,false)')
    assert not p.evaluate('checked || voiceSession')
    p.evaluate("""()=>{
      window.inputs=[];
      selectedTrackSupported=()=>true;
      navigator.mediaDevices.getUserMedia=async constraints=>{
        inputs.push(constraints.audio);
        const track=window.testTrack={stop(){this.stopped=true},addEventListener(){}};
        return {getAudioTracks:()=>[track]};
      };
      Recognition.prototype.start=function(track){this.input=track; this.onstart()};
      preferredMic='headset';
      $('autoVoiceCheck').checked=false;
    }""")
    p.click('#retrySpeech')
    assert p.evaluate("recognizer.input===testTrack && inputs.length===1 && inputs[0].autoGainControl && inputs[0].deviceId.exact==='headset'")
    result([[True,[['twenty seven',.94]]]])
    assert p.input_value('#answer')=='twenty seven'
    p.click('#micCancel')
    assert p.input_value('#answer')=='twenty heaven' and p.evaluate('testTrack.stopped')
    p.click('#micStart')
    assert p.evaluate('voiceSession.pause===2000')
    result([[True,[['and liberty',.98]]]])
    p.click('#micStop')
    assert p.input_value('#answer')=='twenty heaven and liberty'
    assert p.evaluate('testTrack.stopped && !checked')
    # An exposed API may still reject the service. Keep text and release capture.
    prior=p.evaluate('JSON.stringify(records)')
    for code in ['service-not-allowed','network','language-not-supported','not-allowed','audio-capture']:
        p.click('#micStart')
        p.evaluate("code=>recognizer.onerror({error:code})",code)
        assert code in p.inner_text('#micStatus')
        assert p.is_visible('#osDictation') and p.is_enabled('#micStart')
        assert p.evaluate('testTrack.stopped && !checked && !voiceSession')
        p.click('#osDictation')
        assert p.input_value('#answer')=='twenty heaven and liberty'
    p.evaluate("""()=>{navigator.mediaDevices.getUserMedia=async()=>{
      throw new DOMException('Denied','NotAllowedError')
    }}""")
    p.click('#micStart')
    p.wait_for_function("$('micStatus').textContent.includes('denied')")
    assert p.is_visible('#osDictation') and p.is_editable('#answer')
    assert p.evaluate('JSON.stringify(records)')==prior
    p.evaluate("""()=>{
      const check=(ok,label)=>{if(!ok)throw Error(label)};
      const frame=v=>micFrame(Float32Array.from({length:1024},(_,i)=>i%2?v:-v));
      const advice=(v,count,base=0)=>micAdvice(Array.from({length:130},(_,i)=>frame(i<count?v:base)));
      check(micFrame(new Float32Array(1024).fill(.25)).rms===0,'DC offset');
      check(advice(.8,1).includes('No sustained'),'click');
      check(advice(.006,15).includes('quiet'),'quiet voice');
      check(advice(.03,130).includes('stays high'),'background');
      check(advice(1,3).includes('distorted'),'clipping');
      check(advice(.08,30).includes('Microphone working'),'normal');
      for(const levels of [[.05,.04,.001],[.002,.0015,.0002],[.01,.012,.014,.0002]]){
        const detector=makeQuietDetector();
        check(levels.map((v,i)=>quietSample(detector,v,i*60)).at(-1).speech,'short answer');
      }
      const d=makeQuietDetector();
      let time=0;
      const feed=(v,n)=>{let result;while(n--)result=quietSample(d,v,time+=50);return result.speech};
      feed(.0004,15);
      check(!feed(.4,1)&&!feed(.0004,3),'transient');
      check(feed(.006,4),'quiet start');
      check(!feed(.03,50),'steady noise release');
      check(feed(.12,4),'speech over noise');
    }""")
    p.goto('https://study.test/?whisper-test=1')
    assert p.locator('#voiceTrial').count()==0
    p.goto('https://study.test/speech-check.html?engine=browser')
    p.wait_for_selector('#voiceTrial')
    p.evaluate("""()=>{
      const before=JSON.stringify(localStorage);
      const check=(ok,msg)=>{if(!ok)throw Error(msg)};
      const begin=()=>{$('trialStart').click();return window.recognizer};
      const send=(rec,word)=>{
        const r=[{transcript:word}];r.isFinal=true;
        rec.onresult({results:[r]});$('trialStop').click();
      };
      begin().onerror({error:'not-allowed'});
      check($('trialStatus').textContent.includes('blocked'),'permission');
      send(begin(),'chicken balances');
      check($('trialStatus').textContent.includes('differed')&&$('trialStatus').textContent.includes('did not accept'),'misheard');
      const draftRec=begin(),draft=[{transcript:'two'}];draft.isFinal=false;
      draftRec.onresult({results:[draft]});draftRec.onend();
      check($('trialStatus').textContent.includes('only a draft')&&!$('trialStatus').textContent.includes('Grader'),'draft');
      for(const word of ['Checks and balances','2','9','World War 2','Mark Takano','Gavin Newsom','J.D. Vance','435','27','Life and liberty','28','99']){
        send(begin(),word);
        check($('trialStatus').textContent.includes('Phrase matched'),word);
        $('trialKeep').click();
      }
      const totals=$('trialTotals').textContent;
      check(totals.includes('12/12')&&totals.includes('rejected 0/7')&&totals.includes('accepted 0/2'),totals);
      $('trialReset').click();
      for(const word of ['Checks and balances','2','9','World War 2','mark the kano','Gavin Newsom','JDVans']){
        send(begin(),word);
        if(word==='JDVans'||word==='mark the kano'){
          const feedback=$('trialStatus').textContent;
          check(feedback.includes(word)&&feedback.includes('Phrase differed')&&feedback.includes('Possible spelling'),'unmodified transcript');
        }
        $('trialKeep').click();
      }
      check($('trialTotals').textContent.includes('5/7'),'hints cannot add matches');
      $('trialReset').click();
      begin().onerror({error:'no-speech'});$('trialKeep').click();
      check($('trialTotals').textContent.includes('transcript 1'),'silence');
      begin();
      check(before===JSON.stringify(localStorage),'study progress');
      check(nameHint('mark the kano')==='Mark Takano','split surname');
      check(nameHint('JDVans')==='JD Vance','joined initials');
      check(nameHint('J. D. Vans')==='JD Vance','initial punctuation');
      check(!nameHint('Katie Vance')&&!nameHint('J B Vans')&&!nameHint('Vans'),'different person');
      check(!nameHint('JDVans',['JD Vance','JD Vans']),'ambiguous hint');
      check(nameHint('Gavin Newson')==='Gavin Newsom','name spelling');
      check(nameHint('"Marek te cano"')==='Mark Takano','split name');
      check(!nameHint('Mexicano')&&!nameHint('Take-in balances'),'unsafe hint');
    }""")
    p.click('#trialExit')
    p.wait_for_url('https://study.test/')
    assert not errors,errors
    b.close()
print('Speech review: timed auto-check, low confidence, override, primary transcript, restart, manual grading, cancel and both exams passed')
