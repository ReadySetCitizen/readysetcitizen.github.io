"""Synthetic Next -> Listen -> playing timings; not first physical audible output.

Use --html for a baseline revision. Only public bundled audio and isolated progress.
"""
import argparse
import asyncio
import json
import math
import os
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, default=ROOT / 'index.html')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--check-prepared', action='store_true')
    parser.add_argument('--dwell-ms', type=int, default=1600)
    args = parser.parse_args()
    source = args.html.read_text().replace('<head>', '<head><meta name="static-site">')
    results = {}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path='/usr/bin/chromium')
        for delay in [0, 1200]:
            samples = []
            for _ in range(5):
                context = await browser.new_context()
                await context.add_init_script("""if(window===window.top){
                  localStorage.setItem('citizenship-exam-version','2008');
                  localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
                  localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
                  localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
                }""")
                page = await context.new_page()
                await page.route('**/', lambda route: route.fulfill(body=source, content_type='text/html'))

                async def audio(route):
                    if delay:
                        await asyncio.sleep(delay / 1000)
                    await route.fulfill(body=(ROOT / 'audio/heart/w2.mp3').read_bytes(), content_type='audio/mpeg')

                await page.route('**/audio/heart/w2.mp3*', audio)
                await page.goto(os.environ.get('TEST_URL', 'http://localhost:3000/') + '#practicePanel')
                await page.click('#welcomeContinue')
                await page.evaluate("""()=>{
                  const pref=$('autoNarration');
                  if(pref){pref.checked=false;pref.dispatchEvent(new Event('change'))}
                  startNotebook(['w1','w2']);
                }""")
                # Same study dwell in both revisions; next audio may prepare now.
                await page.wait_for_timeout(args.dwell_ms)
                sample = await page.evaluate("""()=>new Promise((resolve,reject)=>{
                  saveGrade(true,deck[i].q);
                  const start=performance.now(), events=[];
                  for(const type of ['loadstart','loadeddata','canplay','playing'])
                    audioPlayer.addEventListener(type,()=>events.push([type,performance.now()-start]),{once:true});
                  const timer=setTimeout(()=>reject(Error('Playback did not start')),8000);
                  audioPlayer.addEventListener('playing',()=>{
                    clearTimeout(timer);resolve({milliseconds:performance.now()-start,events,
                      source:audioPlayer.getAttribute('src').startsWith('blob:')?'prepared blob':'bundled URL',
                      readyState:audioPlayer.readyState,networkState:audioPlayer.networkState,
                      voice:$('speechVoice').value,id:deck[i].id});
                  },{once:true});
                  $('next').click();$('listen').click();
                })""")
                samples.append(sample)
                await context.close()
            ordered = sorted(x['milliseconds'] for x in samples)
            results[str(delay)] = dict(samples=samples, median_ms=ordered[2], p95_ms=ordered[math.ceil(.95 * len(ordered)) - 1])
        await browser.close()
    if args.check_prepared:
        assert results['1200']['p95_ms'] < 500, results['1200']
    text = json.dumps(results, indent=2)
    print(text)
    if args.output:
        args.output.write_text(text + '\n')


if __name__ == '__main__':
    asyncio.run(main())
