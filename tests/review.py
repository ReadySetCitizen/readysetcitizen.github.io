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
 # Compact, independently collapsible notebook groups, in both exam banks.
 for v in [2008,2025]:
  ev(f'changeVersion({v});saveSetup()')
  ids=ev("banks.c.slice(0,8).map(x=>x.id)")
  ev("""ids=>{
   records={};nbSelection.clear();nbOpen.clear();
   const spec=[[10,8,true],[5,4,true],[10,5,true],[10,2,true],[5,1,true],
               [3,2,false],[10,8,false],[5,1,false]];
   ids.forEach((id,i)=>{const [attempts,misses,pending]=spec[i];records[id]={attempts,misses,pending,lastWrong:i===6?'unique-corrected-answer':'wrong',history:[]}});
   records.w1={attempts:2,misses:1,pending:true,history:[]};
   records.r1={attempts:5,misses:1,pending:false,history:[]};
   $('nbNeeds').open=true;$('nbCorrected').open=false;save();showPage('notebook');
  }""",ids)
  assert p.locator('#notebook .nb-summary,#notebook #filter,#notebook #nbSort').count()==0
  assert p.inner_text('#nbNeedsHeading')=='Needs review (6)'
  assert p.inner_text('#nbCorrectedHeading')=='Corrected (4)'
  assert p.locator('#nbNeeds').get_attribute('open') is not None
  assert p.locator('#nbCorrected').get_attribute('open') is None
  def group(which):
   return p.locator(f'#{which}List .nb-card').evaluate_all("els=>els.map(e=>e.dataset.questionId)")
  def card(id):
   return p.locator(f'#history .nb-card[data-question-id="{id}"]')
  assert group('nbNeeds')==[ids[0],ids[1],ids[2],'w1',ids[3],ids[4]]
  assert group('nbCorrected')==[ids[6],ids[5],ids[7],'r1']
  assert card(ids[0]).locator('.nb-accuracy.low').inner_text()=='20% accuracy'
  assert card(ids[2]).locator('.nb-accuracy.medium').inner_text()=='50% accuracy'
  assert card(ids[3]).locator('.nb-accuracy.high').inner_text()=='80% accuracy'
  assert card(ids[0]).locator('.nb-mistakes').inner_text()=='8 mistakes'
  p.locator('#nbCorrectedHeading').focus();p.keyboard.press('Enter')
  assert p.locator('#nbCorrected').get_attribute('open') is not None
  p.click('#nbNeedsHeading')
  assert p.locator('#nbNeeds').get_attribute('open') is None
  ev('dashboard()');assert p.locator('#nbNeeds').get_attribute('open') is None
  assert p.locator('#nbCorrected').get_attribute('open') is not None
  p.click('#nbNeedsHeading')
  p.fill('#nbSearch','unique-corrected-answer')
  assert p.inner_text('#nbNeedsHeading')=='Needs review (0)'
  assert p.inner_text('#nbCorrectedHeading')=='Corrected (1)'
  assert group('nbCorrected')==[ids[6]]
  p.fill('#nbSearch','')
  p.click('#nbTabs [data-kind=w]')
  assert group('nbNeeds')==['w1'] and group('nbCorrected')==[]
  p.click('#nbTabs [data-kind=r]')
  assert group('nbNeeds')==[] and group('nbCorrected')==['r1']
  p.click('#nbTabs [data-kind=all]')
  card(ids[0]).locator('summary').click()
  card(ids[0]).locator('input[type=checkbox]').check()
  card(ids[6]).locator('summary').click()
  card(ids[6]).locator('input[type=checkbox]').check()
  assert p.inner_text('#nbSelected')=='Practice selected (2)'
  p.click('#nbSelected')
  assert ev('deck.map(x=>x.id)')==[ids[0],ids[6]]
  ev("saveGrade(true,'synthetic correct');showPage('notebook')")
  assert ids[0] not in group('nbNeeds') and ids[0] in group('nbCorrected')
  assert ev("id=>[records[id].attempts,records[id].misses,records[id].pending]",ids[0])==[11,8,False]
  ev("id=>{startNotebook([id]);saveGrade(false,'synthetic wrong');showPage('notebook')}",ids[0])
  assert ids[0] in group('nbNeeds') and ids[0] not in group('nbCorrected')
  assert ev("id=>[records[id].attempts,records[id].misses,records[id].pending]",ids[0])==[12,9,True]
  p.click('#nbClearSelection')
  # Retain history/exclusion controls inside the question disclosure.
  if card(ids[1]).get_attribute('open') is None:card(ids[1]).locator('summary').click()
  card(ids[1]).get_by_role('button',name='Remove',exact=True).click()
  card(ids[1]).get_by_role('button',name='Remove & stop saving',exact=True).click()
  assert ev('id=>records[id].excluded',ids[1])
  p.click('#nbExcludedSummary')
  p.get_by_role('button',name='Restore saving',exact=True).click()
  assert ev('id=>!records[id]',ids[1])
  p.click('#nbExcludedSummary')
  for width in [320,390,768,1200]:
   p.set_viewport_size({'width':width,'height':760})
   colors=[]
   for _ in range(2):
    p.click('#themeToggle')
    colors.append(card(ids[2]).locator('.nb-accuracy.medium').evaluate("e=>getComputedStyle(e).color"))
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert colors[0]!=colors[1]
  # Independent bounded pagination, including both groups at once.
  ev("""()=>{records={};for(const [index,x] of banks.c.slice(0,25).entries())records[x.id]={attempts:3,misses:1,pending:index<12,history:[]};save()}""")
  assert p.inner_text('#nbNeedsHeading')=='Needs review (12)' and p.inner_text('#nbCorrectedHeading')=='Corrected (13)'
  assert len(group('nbNeeds'))==len(group('nbCorrected'))==10
  p.locator('#nbNeedsList .nb-pager').get_by_role('button',name='Next →').click()
  assert len(group('nbNeeds'))==2 and len(group('nbCorrected'))==10
  p.locator('#nbCorrectedList .nb-pager').get_by_role('button',name='Next →').click()
  assert len(group('nbCorrected'))==3 and len(group('nbNeeds'))==2
  p.fill('#nbSearch','nonexistent-search-token')
  assert p.inner_text('#nbNeedsHeading')=='Needs review (0)' and p.inner_text('#nbCorrectedHeading')=='Corrected (0)'
  p.fill('#nbSearch','')
  assert len(group('nbNeeds'))==len(group('nbCorrected'))==10
 # Round-trip a real exported backup without changing the data's scoring counters.
 ev("showPage('progressPanel')")
 with p.expect_download() as download:
  p.click('#export')
 backup=download.value.path()
 import json
 with open(backup,encoding='utf-8') as f: saved=json.load(f)
 assert saved['version']==2 and len(saved['records'])==25
 p.locator('#file').set_input_files(backup)
 p.click('#confirmImport')
 ev('saveSetup();showPage("notebook")')
 assert ev("Object.values(records).reduce((sum,r)=>sum+r.attempts,0)")==75
 assert ev("Object.values(records).reduce((sum,r)=>sum+r.misses,0)")==25
 for theme in ['dark','light']:
  print(ev("""t=>{document.documentElement.dataset.theme=t;showPage('aboutPanel');return getComputedStyle(document.querySelector('#aboutPanel p')).color}""",theme))
 assert not errors,errors
 print('Passed')
