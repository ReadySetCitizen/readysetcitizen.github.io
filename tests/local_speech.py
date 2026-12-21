import subprocess, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright

server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='_site'))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(server.server_port)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page()
    p.on('console',lambda m:print(m.text[:240]))
    p.goto(origin)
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
      const result=await run({audio});
      console.log('Synthetic',JSON.stringify(result));
      if(!result.text)throw Error('Empty synthetic transcript');
      w.terminate();
    }""",base64.b64encode(pcm).decode())
    b.close()
