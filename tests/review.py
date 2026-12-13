import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page()
 p.add_init_script("""
 if(!localStorage.getItem('readysetcitizen-setup-v1')) {
   localStorage.setItem('citizenship-exam-version','2008');
   localStorage.setItem('citizenship-studio-civics-profile-v1',JSON.stringify({state:'CA',district:'39',zip:'92508'}));
   localStorage.setItem('readysetcitizen-setup-v1',JSON.stringify({exam:2008,state:'CA',district:'39',zip:'92508'}));
   localStorage.setItem('readysetcitizen-setup-exam-v1','2008');
 }
 """)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 requests=[]
 p.on('request',lambda r:requests.append(r.url) if 'officials/' in r.url else None)
 p.goto(os.environ.get('TEST_URL','http://localhost:3000/'))
 p.wait_for_function('!refreshBusy')
 print(errors,requests)
 ev=p.evaluate
 print(ev('[civicProfile.answers[20],civicProfile.answers[23],$("liveStatus").textContent]'))
 p.reload()
 p.wait_for_function('!refreshBusy')
 assert len(requests)==2
 p.click('#welcomeContinue')
 for v in [2008,2025]:
  ev(f'changeVersion({v});saveSetup()')
  for k in 'cwr':
   ev("""k=>{records={}; for(const x of banks[k].slice(0,3))records[x.id]={pending:true,attempts:1,misses:1,history:[]};save();$('mode').value=k+'m';start()}""",k)
   assert ev('deck.length')==3
   ev('removeNotebook(deck[1].id,true)')
   assert ev('deck.length===2&&pending(kind()).length===2')
   ev('removeNotebook(deck[0].id)')
   assert ev('deck.length===1&&$("stats").textContent==="1 of 1"')
   ev('removeNotebook(deck[0].id)')
   assert ev('done&&deck.length===0&&$("navReview").textContent==="0"')
  assert ev("""()=>{let x=banks.c.find(x=>currentKey(x)===20);return civGrade(x,civicProfile.answers[20][0])}""")
 ev("""()=>{records={w1:{attempts:1,misses:1,pending:true}};save();startNotebook(['w1']);removeNotebook('w1')}""")
 assert ev('done&&deck.length===0')
 for theme in ['dark','light']:
  print(ev("""t=>{document.documentElement.dataset.theme=t;showPage('aboutPanel');return getComputedStyle(document.querySelector('#aboutPanel p')).color}""",theme))
 assert not errors,errors
 print('Passed')
