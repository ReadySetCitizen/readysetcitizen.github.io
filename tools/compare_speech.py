"""Run the site's offline CPU worker on matched public and bundled clips."""
import base64
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import hashlib
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import statistics
import tempfile
import threading
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from evaluate_speech import Quiet, distance, sample, words

BASE = 'whisper-base.en'
SMALL = 'whisper-small.en'
MOON = 'moonshine-base-ONNX'
TINY = 'whisper-tiny.en'
V2 = 'moonshine-streaming-small-ONNX'
LOCK = json.loads(Path('tools/speech-models.json').read_text())
CIVICS = ['a23','a29','a43','a40','a47','a82','a127','a39','a1','a3','a5','a15']
NAMES = 5

def prepare(name, root):
    src = Path('_site/local-speech')
    path = root / 'local-speech'
    path.mkdir()
    manifest = json.loads((src/'assets.json').read_text())
    if name != BASE:
        manifest = {k:v for k,v in manifest.items() if k.endswith(('.wasm','.mjs','.js'))}
        manifest.update(LOCK[name]['files'])
    for key,(size,digest) in manifest.items():
        target = path / key
        target.parent.mkdir(exist_ok=True)
        if (src/key).exists() and hashlib.sha256((src/key).read_bytes()).hexdigest() == digest:
            shutil.copyfile(src/key,target)
        else:
            owner = 'Workmind' if name == V2 else 'onnx-community'
            url = 'https://huggingface.co/'+owner+'/'+name+'/resolve/'+LOCK[name]['revision']+'/'+key
            for retry in range(3):
                try:
                    with urlopen(url, timeout=90) as response:
                        data = response.read(size+1)
                    break
                except OSError:
                    if retry == 2:
                        raise
            if len(data)!=size or hashlib.sha256(data).hexdigest()!=digest:
                raise ValueError('Model integrity failure')
            target.write_bytes(data)
    (path/'assets.json').write_text(json.dumps(manifest))
    shutil.copyfile(src/'worker.js',path/'worker.js')
    return sum(v[0] for v in manifest.values())

def infer(name,cases):
    with tempfile.TemporaryDirectory() as temp:
        size=prepare(name,Path(temp))
        print('Prepared',name,size,flush=True)
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=temp))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            return run(name,server,cases)
        finally:
            server.shutdown()
            server.server_close()

def run(name,server,cases):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto('http://127.0.0.1:'+str(server.server_port)+'/local-speech/assets.json')
        page.evaluate("""async v2=>{
          const worker=new Worker('/local-speech/worker.js'+(v2?'?v2=1':''),{type:'module'});
          window.run=data=>new Promise((resolve,reject)=>{
            const timer=setTimeout(()=>reject(Error('Timed out')),180000);
            worker.onerror=()=>reject(Error('Worker failed'));
            worker.onmessage=({data:r})=>{
              if(r.progress!==undefined)return;
              clearTimeout(timer);
              if(r.error)reject(Error(r.error.slice(0,180)));else resolve(r);
            };
            worker.postMessage(data);
          });
          if((await run({init:true,gpu:false})).ready!=='wasm')throw Error('Expected CPU');
        }""",name==V2)
        page.context.set_offline(True)
        out=[]
        for i,(_,case) in enumerate(cases,1):
            clip = base64.b64encode(case['audio']['bytes']).decode()
            result = page.evaluate("""async clip=>{
              const ctx=new OfflineAudioContext(1,16000,16000);
              const decoded=await ctx.decodeAudioData(Uint8Array.from(atob(clip),c=>c.charCodeAt(0)).buffer);
              const start=performance.now();
              const r=await run({audio:decoded.getChannelData(0)});
              return {text:r.text, rejected:!!r.captureError, ms:performance.now()-start};
            }""",clip)
            out.append((words(result['text']),result['ms']))
            if i % 8 == 0:
                print('Processed',name,i,flush=True)
        browser.close()
    return out

def combine(runs,order,adaptive=False):
    output=[]
    for row in zip(*(runs[n] for n in order),strict=True):
        if adaptive and row[0][0] and row[0][0]==row[1][0]:
            row=row[:2]
        options=[hyp for hyp,_ in row if hyp]
        # Medoid picks an actual transcription. Ties use the declared priority.
        chosen=min(options,key=lambda x:sum(distance(x,y) for y in options),default=[])
        output.append((chosen,sum(ms for _,ms in row)))
    return output

def civics_words(ref):
    text=' '.join(ref)
    return {'two':'2','nine':'9','world war two':'world war ii','world war 2':'world war ii',
            'j d vance':'jd vance'}.get(text,text)

def report(name,run,refs,n):
    speech=run[:n]
    errors=sum(distance(ref,hyp) for ref,(hyp,_) in zip(refs[:n],speech,strict=True))
    total=sum(map(len,refs[:n]))
    exact=sum(hyp==ref for ref,(hyp,_) in zip(refs[:n],speech,strict=True))
    empty=sum(not hyp for hyp,_ in speech)
    scores=[civics_words(hyp)==civics_words(ref) for ref,(hyp,_) in zip(refs[n:],run[n:],strict=True)]
    names=sum(ok for i,ok in enumerate(scores) if i%len(CIVICS)<NAMES)
    def median(rows):
        return round(statistics.median(ms for _,ms in rows)/1000,2)
    line=f'{name} | {errors}/{total} ({errors/total:.1%}) | {exact}/{n} | {empty} | {sum(scores)}/{len(scores)} | {names}/{2*NAMES} | {median(speech)} | {median(run[n:])}'
    print('RESULT',line,flush=True)
    return line

def main():
    cases=sample()
    n=len(cases)
    prompts=json.loads(Path('prompts.json').read_text())
    for voice in ['heart','michael']:
        for key in CIVICS:
            cases.append(('study',{'transcription':prompts[key],'audio':{'bytes':Path(f'audio/{voice}/{key}.mp3').read_bytes()}}))
    refs=[words(case['transcription']) for _,case in cases]
    # Each model uses a single WASM thread. Start the largest model first.
    quick=os.getenv('MOONSHINE_ONLY')=='1'
    order=[V2,MOON] if quick else [SMALL,BASE,MOON,TINY,'moonshine-tiny-ONNX']
    runs={}
    failed=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs={name:pool.submit(infer,name,cases) for name in order}
        for name,job in jobs.items():
            try:
                runs[name]=job.result()
            except Exception as exc:
                print('FAILED',name,str(exc)[:300],flush=True)
                failed.append(name)
    if not quick and all(x in runs for x in order):
        runs['Three-way']=combine(runs,[SMALL,BASE,MOON])
        runs['Five-way']=combine(runs,order)
        runs['Fast pair then Small']=combine(runs,[MOON,TINY,SMALL],True)
    lines=[report(name,run,refs,n) for name,run in runs.items()]
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            print('Model | Word errors | Exact | Empty | Study | Names | Public s | Study s',file=f)
            print('---|---|---|---|---|---|---|---',file=f)
            print(*lines,sep='\n',file=f)
    if failed:
        raise RuntimeError('Failed candidates: '+', '.join(failed))

if __name__=='__main__':
    main()
