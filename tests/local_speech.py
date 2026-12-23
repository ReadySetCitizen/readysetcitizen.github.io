import sys
moon = "--moonshine" in sys.argv
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright

server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='_site'))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(server.server_port)
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
    p=b.new_page()
    p.on('console',lambda m:print(m.text[:240]))
    p.goto(origin+('/?engine=moonshine' if moon else ''))
    p.route('**/audio/heart/*.mp3',lambda r:r.fulfill(path='audio/heart/'+r.request.url.split('/')[-1],content_type='audio/mpeg'))
    p.route('**/audio/michael/a26.mp3',lambda r:r.fulfill(path='audio/michael/a26.mp3',content_type='audio/mpeg'))
    p.evaluate("""async()=>{
      const Native=window.Worker;
      const boots=[];
      try{
        window.Worker=class {
          terminate(){}
          postMessage(data){
            if(data.init)boots.push(data.gpu);
            this.onmessage({data:data.init?{ready:data.gpu?'webgpu':'wasm'}:
              {device:'webgpu',text:'IRTrersRockFly Evidence lush Eisen bicyclechan'}});
          }
        };
        const engine=(await import('./local-speech/client.js?v=2')).localEngine(()=>{});
        if(await engine.load(true)!=='wasm'||String(boots)!=='true,false')throw Error('Bad GPU accepted');
        engine.dispose();
      }finally{window.Worker=Native}
    }""")
    pcm=open('audio/heart/preview.mp3','rb').read()
    import base64
    p.evaluate("""async clip=>{
      const w=new Worker('local-speech/worker.js'+location.search,{type:'module'});
      const run=data=>new Promise((resolve,reject)=>{
        w.onerror=e=>reject(Error(e.message));
        w.onmessage=({data:r})=>{
          if(r.error)reject(Error(r.error));
          else if(r.progress===undefined)resolve(r);
        };w.postMessage(data);
      });
      console.log('Ready',JSON.stringify(await run({init:true})));
      if((await run({audio:new Float32Array(16000)})).text)throw Error('Silence');
      const context=new OfflineAudioContext(1,16000,16000);
      const audio=(await context.decodeAudioData(Uint8Array.from(atob(clip),c=>c.charCodeAt(0)).buffer)).getChannelData(0);
      const start=performance.now();
      const result=await run({audio});
      console.log('First clip ms',performance.now()-start);
      const warm=performance.now();
      const repeat=await run({audio});
      console.log('Repeat clip ms',performance.now()-warm);
      if(!repeat.text)throw Error('Repeat failed');
      console.log('Synthetic',JSON.stringify(result));
      if(!result.text.toLowerCase().includes('supreme law'))throw Error('Empty synthetic transcript');
      for(const name of ['a14','a127']){
        const data=await (await fetch('/audio/heart/'+name+'.mp3')).arrayBuffer();
        const samples=(await context.decodeAudioData(data)).getChannelData(0);
        if(name==='a127'){
          const scale=.008/Math.max(...samples.map(Math.abs));
          for(let i=0;i<samples.length;i++)samples[i]*=scale;
        }
        const heard=(await run({audio:samples})).text.toLowerCase();
        console.log('Clip',name,heard);
        if(name==='a14'?!heard.includes('checks and balances'):!['2','two'].includes(heard.replace(/[.,!]/g,'').trim()))throw Error('Failed '+name);
      }
      w.terminate();
    }""",base64.b64encode(pcm).decode())
    p.goto(origin+'/speech-check.html'+('?engine=moonshine' if moon else ''))
    p.wait_for_selector('#voiceTrial')
    assert p.is_hidden('#trialStart')
    assert not p.evaluate("performance.getEntriesByType('resource').some(e=>e.name.includes('local-speech/'))")
    before=p.evaluate("JSON.stringify(localStorage)")
    p.evaluate("""async()=>{
      const cache=await caches.open(location.search?'rsc-moonshine-v1':'rsc-whisper-base-en-v1');
      const key=(await cache.keys()).find(k=>k.url.includes('transformers.min.js'));
      await cache.put(key,new Response('corrupt'));
    }""")
    p.get_by_text('Load Moonshine' if moon else 'Load Whisper',exact=True).click()
    p.wait_for_function("document.getElementById('trialStatus').textContent.includes('Could not load')")
    p.get_by_text('Load Moonshine' if moon else 'Load Whisper',exact=True).click()
    p.wait_for_selector('#trialStart',timeout=60000)
    p.evaluate("""()=>{
      window.fixture=new AudioContext({sampleRate:48000});
      window.prepare=async id=>{
        const res=await fetch('/audio/heart/'+id+'.mp3');
        window.clip=await fixture.decodeAudioData(await res.arrayBuffer());
      };
      navigator.mediaDevices.getUserMedia=async opts=>{
        window.requested=opts.audio;
        window.output=fixture.createMediaStreamDestination();
        return window.testInput=output.stream;
      };
      window.playQuiet=async()=>{
        await fixture.resume();
        const source=fixture.createBufferSource(),gain=fixture.createGain();
        source.buffer=clip;
        let peak=0;
        for(const v of clip.getChannelData(0))peak=Math.max(peak,Math.abs(v));
        gain.gain.value=.002/peak;
        source.connect(gain).connect(output);
        return new Promise(resolve=>{source.onended=resolve;source.start()});
      };
    }""")
    def listen():
        p.click('#trialStart')
        p.wait_for_function("document.getElementById('trialStatus').textContent.includes('Listening')")
    listen()
    p.wait_for_timeout(400)
    p.click('#trialStop')
    p.wait_for_function("document.getElementById('trialStatus').textContent.includes('not counted')")
    assert p.is_hidden('#trialKeep') and p.inner_text('#trialCount')=='Phrase 1 of 12'
    assert p.evaluate("testInput.getTracks().every(t=>t.readyState==='ended')")
    for name,expected in [('a14','checks and balances'),('a127','phrase matched')]:
        p.evaluate('id=>prepare(id)',name)
        listen()
        assert p.evaluate("requested.noiseSuppression===false")
        p.context.set_offline(True)
        p.evaluate('()=>playQuiet()')
        p.wait_for_timeout(300)
        p.click('#trialStop')
        p.wait_for_selector('#trialKeep',timeout=60000)
        status=p.inner_text('#trialStatus').lower()
        print('Through capture',name,status)
        assert expected in status,status
        assert p.evaluate("testInput.getTracks().every(t=>t.readyState==='ended')")
        p.click('#trialKeep')
        assert before==p.evaluate("JSON.stringify(localStorage)")
        p.context.set_offline(False)
    listen()
    p.evaluate("window.dispatchEvent(new Event('pagehide'))")
    p.wait_for_function("testInput.getTracks().every(t=>t.readyState==='ended')")
    if moon:
        p.add_init_script("""{
          window.workers=[];
          window.Worker=class extends window.Worker{
            constructor(url,opts){super(url,opts);workers.push(String(url))}
          };
          window.SpeechRecognition=class{
            start(track){window.draftTrack=track;window.draftRec=this}
            abort(){window.draftAborted=true}
          };
        }""")
        p.goto(origin)
        p.click('#welcomeContinue')
        p.evaluate("""()=>{
          changeVersion(2008);$('profileZip').value='92508';selectState('CA',false);
          selectDistrict('39');saveSetup();startNotebook(['c7']);
        }""")
        p.set_viewport_size({'width':390,'height':840})
        p.evaluate("document.documentElement.dataset.theme='dark'")
        assert p.is_visible('#voiceSetup')
        assert not p.evaluate("performance.getEntriesByType('resource').some(e=>e.name.includes('moonshine/'))")
        p.focus('#micStart')
        p.keyboard.press('Enter')
        p.fill('#answer','typed during setup')
        p.wait_for_function("!!moonEngine",timeout=60000)
        assert p.input_value('#answer')=='typed during setup'
        assert not p.evaluate('!!voiceSession')
        p.fill('#answer','')
        p.click('#microphoneSettings summary')
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert p.evaluate("workers.some(url=>url.includes('engine=moonshine'))"),p.evaluate('workers')
        assert not p.evaluate('liveSpeech.checked')
        p.check('#liveSpeech')
        requests=[]
        p.context.on('request',lambda req:requests.append(req.url))
        p.reload()
        p.evaluate("()=>{startNotebook(['c7'])}")
        p.wait_for_function('!!moonEngine',timeout=60000)
        assert not p.evaluate('liveSpeech.checked')
        assert p.evaluate("workers.some(url=>url.includes('engine=moonshine'))")
        assert not any('local-speech/' in url and url.split('?')[0].endswith(('.wasm','.onnx','transformers.min.js')) for url in requests),requests
        print('Practice restored Moonshine without model downloads')
        p.evaluate("""()=>{
          window.fixture=new AudioContext({sampleRate:48000});
          window.prepare=async id=>{
            const res=await fetch('/audio/heart/'+id+'.mp3');
            window.clip=await fixture.decodeAudioData(await res.arrayBuffer());
          };
          navigator.mediaDevices.getUserMedia=async opts=>{
            window.requested=opts.audio;
            window.output=fixture.createMediaStreamDestination();
            return window.testInput=output.stream;
          };
          window.playQuiet=async()=>{
            await fixture.resume();
            const source=fixture.createBufferSource(),gain=fixture.createGain();
            source.buffer=clip;
            let peak=0;
            for(const v of clip.getChannelData(0))peak=Math.max(peak,Math.abs(v));
            gain.gain.value=.24/peak;
            source.connect(gain).connect(output);
            return new Promise(resolve=>{source.onended=resolve;source.start()});
          };
        }""")
        p.evaluate("""async()=>{
          // Kokoro reads each numeric answer once. Use the complete clip.
          // Michael gives a clear timing control. Heart can be misheard as Thor.
          await prepare('a26');window.heartFour=clip;
          const response=await fetch('/audio/michael/a26.mp3');
          window.fourClip=await fixture.decodeAudioData(await response.arrayBuffer());
          await prepare('a39');window.nineClip=clip;
          await prepare('a107');window.correctClip=clip;
          await prepare('a127');window.wrongClip=clip;
        }""")
        p.context.set_offline(True)
        failures=[]
        def verify_answer(q):
            state=p.evaluate("""()=>({text:$('answer').value,status:$('micStatus').textContent,checked,lastOK})""")
            print('Synthetic practice',q,state,flush=True)
            if not (state['checked'] and state['lastOK']):
                failures.append(q)
        for year,q in [(2008,'c7'),(2025,'c107')]:
            p.evaluate("""([year,q])=>{
              changeVersion(year);saveSetup();startNotebook([q]);window.clip=wrongClip;
            }""",[year,q])
            p.click('#micStart')
            p.wait_for_function("voiceSession?.ready")
            assert not p.evaluate("!!window.draftRec")
            p.evaluate("()=>playQuiet()")
            p.wait_for_function("voiceSession?.rec.snapshot || !voiceSession",timeout=8000)
            assert p.evaluate("!!voiceSession?.rec.snapshot && !voiceSession.stopping && !checked")
            p.wait_for_function("!voiceSession",timeout=24000)
            assert p.input_value('#answer').strip(' .').lower() in ('two','2')
            assert not p.evaluate('checked')
            assert p.evaluate("testInput.getTracks().every(t=>t.readyState==='ended')")
            p.click('#micStart')
            p.wait_for_function('voiceSession?.ready')
            p.click('#micCancel')
            assert p.evaluate("!checked && testInput.getTracks().every(t=>t.readyState==='ended')")
            p.evaluate("()=>{window.clip=correctClip;$('answer').value='';micButtons()}")
            p.click('#micStart')
            p.wait_for_function('voiceSession?.ready')
            if year==2025:
                p.wait_for_timeout(530)
            p.evaluate('()=>playQuiet()')
            p.wait_for_function('!voiceSession',timeout=24000)
            verify_answer(p.evaluate('deck[i].id'))
        # A recognition miss must never be recorded as a learner error.
        p.evaluate("()=>{changeVersion(2008);saveSetup();startNotebook(['c26']);window.clip=heartFour}")
        p.click('#micStart')
        p.wait_for_function('voiceSession?.ready')
        p.evaluate('()=>playQuiet()')
        p.wait_for_function('!voiceSession',timeout=9000)
        heard = p.input_value('#answer').strip(' .,!?').lower()
        print('Heart single four:', heard, flush=True)
        assert heard
        if heard in ('four','4'):
            verify_answer('c26')
        else:
            assert not p.evaluate('checked')
        for delay in [0,230,510]:
            p.evaluate("""()=>{
              changeVersion(2008);saveSetup();startNotebook(['c26']);window.clip=fourClip;
            }""")
            p.click('#micStart')
            p.wait_for_function('voiceSession?.ready')
            p.evaluate("""()=>{
              const rec=voiceSession.rec,stop=rec.stop.bind(rec),preview=rec.onpreview;
              window.previewAt=0;
              rec.onpreview=text=>{window.previewAt=performance.now();preview(text)};
              rec.stop=()=>{window.stopAt=performance.now();return stop()};
            }""")
            p.wait_for_timeout(delay)
            p.evaluate('()=>playQuiet()')
            p.wait_for_function('!voiceSession',timeout=9000)
            verify_answer(p.evaluate('deck[i].id'))
            print('Synthetic timing ms',p.evaluate("""()=>({
              previewLead:previewAt?Math.round(stopAt-previewAt):null,
              afterStop:Math.round(performance.now()-stopAt)
            })"""))
        for year,q in [(2008,'c39'),(2025,'c153')]:
            p.evaluate("""([year,q])=>{
              changeVersion(year);saveSetup();startNotebook([q]);window.clip=nineClip;
            }""",[year,q])
            p.click('#micStart')
            p.wait_for_function('voiceSession?.ready')
            assert p.evaluate("requested.noiseSuppression===false")
            if year==2025:
                p.wait_for_timeout(340)
            p.evaluate('()=>playQuiet()')
            p.wait_for_function('!voiceSession',timeout=9000)
            assert p.input_value('#answer').strip(' .').lower() in ('nine','9'),p.input_value('#answer')
            assert p.evaluate('checked && lastOK')
        p.evaluate("()=>{startNotebook(['c153']);$('microphoneSettings').open=true}")
        p.check('#liveSpeech')
        p.click('#micStart')
        p.wait_for_function('voiceSession?.ready')
        p.evaluate("""()=>{
          const row=Object.assign([{transcript:'two'}],{isFinal:true});
          draftRec.onresult({results:[row]});
        }""")
        assert p.input_value('#answer')=='two' and not p.evaluate('checked')
        p.evaluate('()=>playQuiet()')
        p.wait_for_function('!voiceSession',timeout=12000)
        assert p.input_value('#answer').strip(' .').lower() in ('nine','9')
        assert not p.evaluate('checked')
        assert p.evaluate("draftAborted&&draftTrack.readyState==='ended'")
        p.context.set_offline(False)
        p.evaluate("()=>{startNotebook(['c153']);}")
        p.evaluate("document.getElementById('microphoneSettings').open=true")
        p.click('#moonButton')
        assert p.evaluate("!moonEngine")
        assert not failures,failures
    b.close()
