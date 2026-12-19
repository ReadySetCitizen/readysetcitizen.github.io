"""Final-audit regressions: stored progress, backups, lazy history and safe text.

All records are synthetic. Never submits feedback or opens a real microphone.
"""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get('AUDIT_HTML', ROOT / 'index.html')).read_text().replace('<head>', '<head><meta name="static-site">')
GOOD = {'attempts': 2, 'misses': 1, 'pending': True, 'lastWrong': '<img src=x onerror="window.auditInjected=true">',
        'lastAt': 1700000000000, 'history': [{'ok': False, 'answer': '<img src=x onerror="window.auditInjected=true">', 'at': 1700000000000},
                                         {'ok': True, 'answer': 'corrected by learner', 'at': 1700000000001}]}
stored = {'c1': GOOD, 'c101': GOOD, 'w1': GOOD, 'c2': None, 'c3': {'attempts': -1, 'misses': 0, 'pending': True},
          '__proto__': GOOD, 'constructor': GOOD}
raw = json.dumps(stored)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium')
    p = b.new_page()
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    seed_script = """if(window===window.top){
      localStorage.setItem('civicready-disclaimer-v1','yes');
      localStorage.setItem('citizenship-exam-version','2008');
      localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
      localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
      localStorage.setItem('uscis-practice-v2',RAW);
    }""".replace('RAW', json.dumps(raw))
    p.add_init_script(seed_script)
    p.route('**/', lambda r: r.fulfill(body=SOURCE, content_type='text/html'))
    p.goto(os.environ.get('TEST_URL', 'http://localhost:3000/'))
    assert p.locator('#homePanel').is_visible(), errors
    assert not errors, errors
    assert p.evaluate('Object.keys(records).sort()') == ['c1', 'c101', 'w1']
    assert p.evaluate('localStorage.getItem(key)') == raw  # No destructive rewrite on load.
    assert p.evaluate('records.c1') == GOOD
    assert 'unreadable' in p.inner_text('#saveStatus')
    assert not p.evaluate("activeItem('__proto__') || activeItem('constructor')")
    assert p.evaluate("cleanProfile({state:'__proto__'}).state===baseProfile.state")
    assert p.evaluate("cleanProfile({state:'constructor'}).state===baseProfile.state")
    assert p.evaluate("cleanProfile({state:{toString:null}}).state===baseProfile.state")
    assert p.evaluate("cleanProfile({state:'CA',zip:{toString:null},district:{toString:null},lastFetch:{toString:null},verified:{20:{toString:null}}}).lastFetch===null")
    p.evaluate("showPage('notebook')")
    assert p.locator('.nb-attempt').count() == 0
    p.locator('.nb-card[data-question-id="c1"] summary').click()
    p.wait_for_function("document.querySelector('.nb-card[data-question-id=\"c1\"]')?.querySelectorAll('.nb-attempt').length===2")
    assert p.locator('.nb-card[data-question-id="c1"] .nb-attempt').count() == 2
    assert p.locator('.nb-card-body img').count() == 0 and not p.evaluate('!!window.auditInjected')
    assert p.locator('.nb-card-body').inner_text().find('<img') >= 0
    # Search still sees a collapsed history; expanding remains lazy and preserves order.
    p.fill('#nbSearch', 'corrected by learner')
    assert p.locator('.nb-card').count() == 2
    p.fill('#nbSearch', '')
    p.evaluate("()=>{changeVersion(2025);saveSetup();showPage('notebook')}")
    assert p.locator('.nb-card[data-question-id="c101"]').count() == 1
    assert p.evaluate('records.c1') == GOOD  # Other bank and overrides are retained.
    # A single record with a long history must stay complete in the saved/exported data.
    p.evaluate("""()=>{
      records.c101={attempts:1000,misses:500,pending:true,lastWrong:'synthetic',lastAt:1700000000000,
        history:Array.from({length:1000},(_,n)=>({ok:n%2===0,answer:'attempt '+n,at:1700000000000+n}))};
      nbOpen.clear();save();showPage('notebook');
    }""")
    assert p.locator('.nb-attempt').count() == 0
    p.locator('.nb-card[data-question-id="c101"] summary').click()
    p.wait_for_function("document.querySelector('.nb-card[data-question-id=\"c101\"]')?.querySelectorAll('.nb-attempt').length===1000")
    assert p.locator('.nb-card[data-question-id="c101"] .nb-attempt').count() == 1000
    p.evaluate("showPage('progressPanel')")
    with p.expect_download() as download:
        p.click('#export')
    exported = json.loads(Path(download.value.path()).read_text())
    assert exported['version'] == 2 and len(exported['records']['c101']['history']) == 1000
    payload = {'name': 'synthetic-backup.json', 'mimeType': 'application/json', 'buffer': json.dumps(exported).encode()}
    p.locator('#file').set_input_files(payload)
    p.click('#confirmImport')
    assert p.evaluate('records.c101.attempts') == 1000
    assert p.evaluate('records.c101.misses') == 500
    assert p.evaluate('records.c101.history.length') == 1000
    assert p.evaluate('records.c1.history[1].answer') == 'corrected by learner'
    # Invalid zero-attempt history cannot manufacture a graded answer.
    assert p.evaluate("""()=>cleanRecords({c1:{attempts:0,misses:0,pending:false,history:[{ok:true,answer:'fake',at:1}]}}).c1.history.length""") == 0
    # Reject array-shaped imports before asking to replace the current records.
    p.locator('#file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"version":2,"records":[]}'} )
    p.wait_for_function("importStatus.textContent.includes('Could not import')")
    assert 'Could not import' in p.inner_text('#importStatus')
    assert p.evaluate('records.c101.history.length') == 1000
    # Readable history remains usable and exportable if writes become unavailable.
    q=b.new_page()
    q.on('pageerror',lambda e:errors.append(str(e)))
    q.add_init_script(seed_script+"""
      const originalSet=Storage.prototype.setItem;
      Storage.prototype.setItem=function(k,v){
        if(k==='uscis-practice-v2')throw new DOMException('quota','QuotaExceededError');
        return originalSet.call(this,k,v);
      };
    """)
    q.route('**/',lambda r:r.fulfill(body=SOURCE,content_type='text/html'))
    q.goto(os.environ.get('TEST_URL','http://localhost:3000/'))
    assert q.evaluate('records.c1')==GOOD
    assert not q.evaluate('storageOK')
    assert 'storage unavailable' in q.inner_text('#saveStatus')
    q.evaluate("()=>{startNotebook(['c1']);saveGrade(true,'after failed write')}")
    assert q.evaluate('records.c1.attempts')==3
    assert q.evaluate('records.c1.history.slice(0,2)')==GOOD['history']
    assert not errors, errors
    b.close()
print('Reliability: malformed storage, both banks, safe text, lazy 1000-attempt history and backup restoration passed')
