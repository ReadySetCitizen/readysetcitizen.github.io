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
    p.goto(origin)
    p.route('**/audio/jenny/*.mp3',lambda r:r.fulfill(path='audio/jenny/'+r.request.url.split('/')[-1],content_type='audio/mpeg'))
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
    pcm=open('audio/jenny/preview.mp3','rb').read()
    import base64
    p.evaluate("""async clip=>{
      const w=new Worker('local-speech/worker.js',{type:'module'});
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
        const data=await (await fetch('/audio/jenny/'+name+'.mp3')).arrayBuffer();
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
    p.goto(origin+'/?whisper-test=1')
    p.click('#welcomeContinue')
    p.wait_for_selector('#voiceTrial[open]')
    assert p.is_hidden('#trialStart')
    assert not p.evaluate("performance.getEntriesByType('resource').some(e=>e.name.includes('local-speech/'))")
    before=p.evaluate("JSON.stringify(records)")
    p.evaluate("""async()=>{
      const cache=await caches.open('rsc-whisper-base-en-v1');
      const key=(await cache.keys()).find(k=>k.url.includes('transformers.min.js'));
      await cache.put(key,new Response('corrupt'));
    }""")
    p.get_by_text('Load Whisper',exact=True).click()
    p.wait_for_function("document.getElementById('trialStatus').textContent.includes('Could not load')")
    p.get_by_text('Load Whisper',exact=True).click()
    p.wait_for_selector('#trialStart',timeout=60000)
    p.evaluate("""()=>{
      const get=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
      navigator.mediaDevices.getUserMedia=async opts=>window.testInput=await get(opts);
    }""")
    p.click('#trialStart')
    p.wait_for_function("document.getElementById('trialStatus').textContent.includes('Listening')")
    p.context.set_offline(True)
    p.wait_for_timeout(900)
    p.click('#trialStop')
    p.wait_for_selector('#trialKeep',timeout=60000)
    assert p.evaluate("testInput.getTracks().every(t=>t.readyState==='ended')")
    p.click('#trialKeep')
    assert before==p.evaluate("JSON.stringify(records)")
    p.context.set_offline(False)
    p.click('#trialStart')
    p.wait_for_function("document.getElementById('trialStatus').textContent.includes('Listening')")
    p.click('#trialExit')
    p.wait_for_function("testInput.getTracks().every(t=>t.readyState==='ended')")
    b.close()
