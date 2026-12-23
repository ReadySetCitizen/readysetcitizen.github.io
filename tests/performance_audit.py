"""Synthetic Chromium performance/retention audit; no real learner data or audio.

Run against a local static build. --html compares an earlier raw HTML revision.
CPU throttling is an approximation, not a physical mobile-device measurement.
"""
import argparse
import json
import os
from pathlib import Path
import statistics
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SETUP = """if(window===window.top){
 localStorage.setItem('civicready-disclaimer-v1','yes');
 localStorage.setItem('citizenship-exam-version','2008');
 localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
 localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
 localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
}"""
OBSERVERS = """window.auditLongTasks=[];window.auditLCP=0;
new PerformanceObserver(list=>auditLongTasks.push(...list.getEntries().map(e=>e.duration))).observe({type:'longtask',buffered:true});
new PerformanceObserver(list=>{auditLCP=list.getEntries().at(-1).startTime}).observe({type:'largest-contentful-paint',buffered:true});
"""


def snapshot(page, cdp):
    page.wait_for_timeout(100)
    cdp.send('HeapProfiler.collectGarbage')
    metrics = {x['name']: x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    return dict(heap_bytes=metrics['JSHeapUsedSize'], nodes=metrics['Nodes'],
                listeners=metrics['JSEventListeners'], documents=metrics['Documents'],
                dom_nodes=page.locator('*').count(),
                prepared_bundled=page.evaluate('readyBundled.size'),
                prepared_neural=0)  # Retained for comparison to prior runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, default=ROOT / 'index.html')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    source = args.html.read_text().replace('<head>', '<head><meta name="static-site">')
    url = os.environ.get('TEST_URL', 'http://localhost:3000/')
    results = {'startup': {}, 'extended': {}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
        results['browser'] = browser.version
        for name, rate in [('desktop', 1), ('mobile_cpu4', 4)]:
            runs = []
            for _ in range(3):
                p = browser.new_page(viewport={'width': 390 if rate == 4 else 1200, 'height': 844})
                p.add_init_script(SETUP)
                p.add_init_script(OBSERVERS)
                p.route('**/', lambda r: r.fulfill(body=source, content_type='text/html'))
                cdp = p.context.new_cdp_session(p)
                cdp.send('Performance.enable')
                cdp.send('Emulation.setCPUThrottlingRate', {'rate': rate})
                requests = []
                p.on('request', lambda req: requests.append(req.url.split('?')[0].replace(url, '/')))
                p.goto(url)
                p.wait_for_timeout(700)
                data = p.evaluate("""()=>({dom_ready_ms:performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
                  fcp_ms:performance.getEntriesByName('first-contentful-paint')[0]?.startTime,
                  lcp_ms:auditLCP,long_tasks:auditLongTasks,
                  transferred_bytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0),
                  bank_rows:document.querySelectorAll('#bankList>*').length})""")
                data['requests'] = requests
                data['memory'] = snapshot(p, cdp)
                runs.append(data)
                p.close()
            results['startup'][name] = {'runs': runs, 'median_dom_ready_ms': statistics.median(r['dom_ready_ms'] for r in runs)}
        # 100 stored attempts on each active civics question; no audio recognition.
        p = browser.new_page()
        p.add_init_script(SETUP)
        p.route('**/', lambda r: r.fulfill(body=source, content_type='text/html'))
        p.goto(url + '#practicePanel')
        cdp = p.context.new_cdp_session(p)
        cdp.send('Performance.enable')
        p.evaluate("""()=>{
          $('autoNarration').checked=false;
          records={};for(const [j,x] of oldCivics.entries())records[x.id]={attempts:100,misses:50,pending:j%2===0,
            lastWrong:'synthetic',lastAt:1700000000000,history:Array.from({length:100},(_,k)=>({ok:k%2===0,answer:'synthetic answer',at:1700000000000+k}))};
          dashboard();startNotebook(['c1']);
        }""")
        results['extended']['initial'] = snapshot(p, cdp)
        latencies = []
        checkpoints = []
        for n in range(1, 201):
            latencies.append(p.evaluate("""()=>{const t=performance.now();saveGrade(false,'synthetic answer');render();return performance.now()-t}"""))
            if n in [50, 100, 200]:
                checkpoints.append({'attempt': n, **snapshot(p, cdp)})
        results['extended']['checkpoints'] = checkpoints
        results['extended']['grade_render_median_ms'] = statistics.median(latencies)
        results['extended']['grade_render_p95_ms'] = sorted(latencies)[189]
        # Check retained resources after leaving, not only active DOM churn.
        p.evaluate("showPage('homePanel')")
        results['extended']['after_exit'] = snapshot(p, cdp)
        if args.check:
            assert all(not any('/audio/' in req for req in run['requests']) for case in results['startup'].values() for run in case['runs']), 'Homepage prepared unused audio'
            assert all(run['bank_rows']==0 for case in results['startup'].values() for run in case['runs']), 'Homepage rendered the hidden study library'
            assert results['extended']['initial']['dom_nodes'] < 5000, 'Collapsed history created too much DOM'
            assert checkpoints[-1]['nodes'] < checkpoints[0]['nodes'] + 1000, 'Nodes grow across repeated grading'
            assert checkpoints[-1]['heap_bytes'] < checkpoints[0]['heap_bytes'] + 5_000_000, 'Unexpected retained heap growth'
        p.close()
        browser.close()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps({k: v if k != 'startup' else {n: {'median_dom_ready_ms': x['median_dom_ready_ms']} for n, x in v.items()} for k, v in results.items()}, indent=2))


if __name__ == '__main__':
    main()
