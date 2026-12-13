import os
from playwright.sync_api import sync_playwright
from datetime import datetime,timezone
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
 payload={'checkedAt':datetime.now(timezone.utc).isoformat(),'data':{'senate':['Test One','Test Two'],'house':{'39':'Test Member'},'governor':'Test Governor','federal':{'28':'Test President'}},'errors':{}}
 p.route('**/officials/*.json',lambda r:r.fulfill(json=payload))
 p.goto(os.environ.get('TEST_URL','http://localhost:3000/'))
 p.wait_for_function('!refreshBusy')
 for v in [2008,2025]:
  p.evaluate(f'changeVersion({v});saveSetup()')
  for n,a in [(20,'Test One'),(23,'Test Member'),(43,'Test Governor'),(28,'Test President')]:
   assert p.evaluate("""([n,a])=>{const x=banks.c.find(x=>currentKey(x)===n);return x.a.includes(a)&&civGrade(x,a)}""",[n,a])
 payload['data']={'house':{'39':''}}
 payload['errors']={'senate':'unavailable'}
 p.evaluate('refreshOfficials()')
 assert p.evaluate('!civicProfile.answers[23].length&&civicProfile.answers[20][0]==="Test One"')
 payload['checkedAt']='2020-01-01T00:00:00Z'
 payload['data']={'senate':['Outdated','Stale']}
 p.evaluate('refreshOfficials()')
 assert p.evaluate('civicProfile.answers[20][0]==="Test One"')
 print('Updates, vacancies, partial failures and stale snapshots passed')
