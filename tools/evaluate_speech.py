"""Independent browser ASR smoke test. Only aggregate results leave this process."""
import argparse
import base64
from collections import Counter, defaultdict
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import os
import re
import statistics
import threading
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
import pyarrow.parquet as pq

SOURCE = ('https://huggingface.co/datasets/Trelis/cv-en-scripted-test-500/resolve/'
          '7f718b7a0cb0a5120d1483ef6f71e11b572d57b7/data/test-00000-of-00001.parquet')
SHA256 = '2936c6aa513b5bf663e1bf3c4db08b88f6582c7ecc95c413fcaa95a61751c47a'

def words(text):
    return re.findall(r"[^\W_]+", text.casefold().replace("’", "").replace("'", ""))

def distance(ref, hyp):
    row = list(range(len(hyp)+1))
    for i, token in enumerate(ref, 1):
        nxt = [i]
        for j, other in enumerate(hyp, 1):
            nxt.append(min(nxt[-1]+1, row[j]+1, row[j-1]+(token != other)))
        row = nxt
    return row[-1]

def sample(held_out=False):
    with urlopen(SOURCE, timeout=60) as response:
        raw = response.read(20444205)
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError('Unexpected evaluation corpus')
    rows = pq.read_table(io.BytesIO(raw), columns=[
        'audio','client_id','transcription','accents','id','duration']).to_pylist()
    groups = defaultdict(list)
    for r in rows:
        label = (r['accents'] or '').strip().casefold()
        ref = words(r['transcription'])
        if label and r['client_id'] and 2 <= len(ref) <= 14 and r['duration'] <= 8:
            groups[label].append(r)
    for group in groups.values():
        group.sort(key=lambda r: hashlib.sha256(r['id'].encode()).digest())
    picked, speakers, texts = [], set(), set()
    limit = 96 if held_out else 48
    while len(picked) < limit:
        count = len(picked)
        for label in sorted(groups):
            while groups[label]:
                row = groups[label].pop()
                key = tuple(words(row['transcription']))
                if row['client_id'] in speakers or key in texts:
                    continue
                speakers.add(row['client_id'])
                texts.add(key)
                picked.append((label,row))
                break
            if len(picked) == limit:
                break
        if count == len(picked):
            break
    if held_out:
        # Keep both exclusion sets intact across the original 48 and the next batch.
        picked = picked[48:]
    counts = Counter(label for label,_ in picked)
    print('Coverage', len(picked), 'speaker IDs,',len(counts),'labels, group sizes',sorted(counts.values()),flush=True)
    if len(picked) < 12 or len(counts) < 3:
        raise ValueError('Insufficient independent speakers or labels')
    return picked

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def evaluate(engine, held_out):
    cases = sample(held_out)
    worker = '/local-speech/worker.js'
    if engine == 'moonshine':
        worker += '?engine=moonshine'
    server = ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory='_site'))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto('http://127.0.0.1:'+str(server.server_port)+'/local-speech/assets.json')
        page.evaluate("""async url=>{
          const worker=new Worker(url,{type:'module'});
          window.run=data=>new Promise((resolve,reject)=>{
            const timer=setTimeout(()=>reject(Error('Timed out')),90000);
            worker.onerror=()=>reject(Error('Worker failed'));
            worker.onmessage=({data:r})=>{
              if(r.progress!==undefined)return;
              clearTimeout(timer);
              if(r.error)reject(Error('Inference failed'));else resolve(r);
            };
            worker.postMessage(data);
          });
          if((await run({init:true,gpu:false})).ready!=='wasm')throw Error('Expected CPU');
        }""", worker)
        page.context.set_offline(True)
        total = errors = exact = missing = rejected = 0
        times = []
        for i,(_,case) in enumerate(cases,1):
            clip = base64.b64encode(case['audio']['bytes']).decode()
            result = page.evaluate("""async clip=>{
              const ctx=new OfflineAudioContext(1,16000,16000);
              const decoded=await ctx.decodeAudioData(Uint8Array.from(atob(clip),c=>c.charCodeAt(0)).buffer);
              const start=performance.now();
              const r=await run({audio:decoded.getChannelData(0)});
              return {text:r.text, rejected:!!r.captureError, ms:performance.now()-start};
            }""",clip)
            ref, hyp = words(case['transcription']), words(result['text'])
            total += len(ref)
            errors += distance(ref,hyp)
            exact += ref == hyp
            missing += not hyp
            rejected += result['rejected']
            if not result['rejected']:
                times.append(result['ms'])
            if i % 8 == 0:
                print('Processed',i,flush=True)
        browser.close()
    server.shutdown()
    labels = len(set(label for label,_ in cases))
    batch = 'held-out' if held_out else 'original'
    latency = f'{statistics.median(times)/1000:.2f} s' if times else 'unavailable'
    report = (f'{engine} ({batch}) · {len(cases)} unique speaker IDs across {labels} labels. '
              f'Exact sentences {exact}/{len(cases)}. Word errors {errors}/{total} ({errors/total:.1%}). '
              f'Empty {missing}, including {rejected} gated clips. Median CPU {latency}.')
    print('RESULT',report)
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as summary:
            summary.write('Common Voice English · Chromium WASM\n\n'+report+'\n')
    if missing == len(cases) or errors >= total:
        raise RuntimeError('Recognition smoke test failed')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', choices=['whisper', 'moonshine'], default='whisper')
    parser.add_argument('--held-out', action='store_true', help='Exclude original speakers and sentences')
    args = parser.parse_args()
    evaluate(args.engine, args.held_out)
