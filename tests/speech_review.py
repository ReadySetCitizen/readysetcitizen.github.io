"""Synthetic Web Speech events and review behavior, no microphone or network."""
from pathlib import Path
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
    p.route('**/*',lambda r:r.fulfill(body=source,content_type='text/html') if r.request.is_navigation_request() else r.abort())
    p.goto('https://study.test/')
    p.click('#welcomeContinue')
    p.evaluate("()=>{changeVersion(2008);$('profileZip').value='92508';selectState('CA',false);selectDistrict('39');saveSetup()}")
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
        assert p.evaluate('recognizer.maxAlternatives')==3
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
    def verify_review(q,parts,previous=''):
        before=attempts();begin(q,previous);result(parts);finish();reviewed();assert attempts()==before
    for q,good,bad in [('c7','twenty seven','twenty eight'),('c107','twenty seven','twenty eight')]:
        before=attempts();begin(q);result([[True,[[good,.91]]]]);finish()
        assert p.evaluate('checked&&lastOK') and attempts()==before+1
        verify_review(q,[[True,[[bad,.99]]]])
        assert p.input_value('#answer')==bad
        p.click('#check')
        assert p.evaluate('checked&&!lastOK') and attempts()==before+2
        verify_review(q,[[True,[[good,.31]]]])
        verify_review(q,[[True,[[good,.95],[bad,.70]]]])
        assert p.input_value('#answer')==good
        p.click('#check');assert p.evaluate('checked&&lastOK')
        before=attempts();begin(q);result([[True,[[good,.95],['27',.7]]]]);finish()
        assert p.evaluate('checked&&lastOK') and attempts()==before+1
        verify_review(q,[[True,[[bad,0]]]])
        verify_review(q,[[False,[[good,.99]]]])
        verify_review(q,[[True,[[good,.99]]]],previous='I think')
        before=attempts();begin(q);p.evaluate('recognizer.onnomatch()');reviewed();assert attempts()==before
    # Alternative changes meaning only after segments are joined.
    before=attempts();begin('c9');result([[True,[['life',.95],['light',.7]]],[True,[['and liberty',.95]]]])
    finish();reviewed();assert attempts()==before
    # Retain uncertainty across recognition restarts, and preserve original transcript.
    before=attempts();begin('c9');result([[True,[['life',.95],['light',.7]]]])
    p.evaluate("()=>{recognizer.onend();clearTimeout(voiceSession.restartTimer);openRecognition(voiceSession)}")
    result([[True,[['and liberty',.95]]]]);finish();reviewed()
    assert attempts()==before and p.input_value('#answer')=='life and liberty'
    p.fill('#answer','life and liberty');p.click('#check');assert p.evaluate('checked&&lastOK')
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
    # Use the alternative the learner explicitly selects. Never choose based on grading.
    begin('c7');result([[True,[['twenty heaven',.88],['twenty seven',.74]]]])
    finish();reviewed()
    p.locator('#heardChoices button').first.click()
    assert p.input_value('#answer')=='twenty seven' and not p.evaluate('checked')
    assert p.is_hidden('#heardChoices')
    # Quiet speech can still be transcribed after the meter stops seeing loud samples.
    begin('c7')
    p.evaluate("Object.assign(voiceSession,{monitor:true,heardSound:true,lastActivity:1})")
    result([[False,[['twenty',0]]]])
    assert p.evaluate('voiceSession.lastActivity>1')
    result([[True,[['twenty heaven',.8]]]])
    finish();reviewed()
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
    p.locator('#heardChoices button').last.click()
    assert p.evaluate("recognizer.input===testTrack && inputs.length===1 && inputs[0].autoGainControl && inputs[0].deviceId.exact==='headset'")
    result([[True,[['twenty seven',.94]]]])
    assert p.input_value('#answer')=='twenty seven'
    p.click('#micCancel')
    assert p.input_value('#answer')=='twenty heaven' and p.evaluate('testTrack.stopped')
    p.click('#micStart')
    result([[True,[['and liberty',.98]]]])
    p.click('#micStop')
    assert p.input_value('#answer')=='twenty heaven and liberty'
    assert p.evaluate('testTrack.stopped && !checked')
    assert not errors,errors
    b.close()
print('Speech review: correct auto-check, wrong/unclear confirmation, alternatives, restart, manual grading, cancel and both exams passed')
