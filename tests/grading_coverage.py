"""Audit every civics question, listed answers, distinct counts and semantic edge cases.
Synthetic fixed profile: no real learner data, network, or current-officeholder claims.
"""
import itertools
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
PROFILE = json.loads('''{"20":["Alex Padilla","Adam Schiff"],"23":["Mark Takano"],"28":["Donald Trump"],"29":["JD Vance"],"39":["9"],"40":["John Roberts"],"43":["Gavin Newsom"],"44":["Sacramento"],"46":["Republican Party"],"47":["Mike Johnson"]}''')
CASES = json.loads('''[["c24","the people of the state",true],["c131","the people of the state",true],["c131","everyone in their state",true],["c133","everyone in their district",true],["c131","people of another state",false],["c133","people of the entire country",false],["c49","vote for federal election",true],["c50","voting for a federal election",true],["c50","vote in a local election",false],["c50","do not vote in a federal election",false],["c7","I think there are twenty seven amendments",true],["c7","twenty seven (28)",false],["c107","27 amendments",true],["c107","twenty seven or twenty eight",false],["c107","twenty-seven (27)",true],["c19","six year term",true],["c122","a term of six years",true],["c122","five years",false],["c53","do important work for the nation",true],["c51","freedom of speech and freedom of religion are illegal",false],["c165","right to speak freely, right to practice any religion, freedom of assembly",true],["c165","free speech and freedom of speech and religion",false],["c167","follow the laws and support the Constitution",true],["c167","follow the laws and obey the laws",false],["c64","West Virginia, New York, Massachusetts",false],["c181","West Virginia, New York, Massachusetts, Maryland, Delaware",false],["c64","Virginia, New York, Massachusetts",true],["c181","Virginia, New York, Massachusetts, Maryland, Delaware",true],["c36","secretary of defense and secretary of defence",false],["c148","Secretary of War and Secretary of Defense",false],["c148","Secretary of Defense and Attorney General",true],["c20","Senator Padilla",true],["c123","I think it is Alex Padilla",true],["c123","Wrong Padilla",false],["c23","Mark Takano",true],["c129","Representative Takano",true],["c129","John Takano",false],["c28","President Donald Trump",true],["c138","wrong Trump",false],["c139","J. D. Vance",true],["c139","John Vance",false],["c40","Chief Justice John Roberts",true],["c157","Jane Roberts",false],["c45","Democratic and Republican",true],["c45","Democratic, Democratic",false],["c81","Japan, Germany, Japan",false],["c116","legislative, executive, legislative",false],["c119","senate, senate",false],["c165","freedom of speech, religion and assembly",true]]''')
# USCIS responses independent of the displayed bank. Preserve distinct counts and negation.
CASES += [
    ('c100','Juneteenth and Thanksgiving',True),
    ('c100','Juneteenth',False), ('c100','Juneteenth and Juneteenth',False),
    ('c100','Juneteenth and Halloween',False), ('c226','Juneteenth and Thanksgiving',False),
    ('c177','They did not have self-government.',True),
    ('c177','No self-government',True), ('c177','Taxation without representation',True),
    ('c177','Coercive Acts',True), ('c177','Intolerable (Coercive) Acts',True),
    ('c177','Tea Act',True), ('c177','They had self-government',False),
    ('c177','It was not high taxes',False),
    ('c213','Worked to ensure that people would “not be judged by the color of their skin, but by the content of their character”',True),
    ('c213','Worked to ensure people would be judged by the content of their character rather than the color of their skin',True),
    ('c213','He never fought for civil rights',False),
    ('c215','Terrorists took over two planes and crashed them into the World Trade Center in New York City',True),
    ('c215','Terrorists took over a plane and crashed into the Pentagon in Arlington, Virginia',True),
    ('c215','Terrorists took over a plane originally aimed at Washington, D.C., and crashed in a field in Pennsylvania',True),
    ('c215','A plane',False), ('c215','The Pentagon',False),
]
for pair,good,bad in [
    (('c28','c138'),'Donald J. Trump','Donald X. Trump'),
    (('c40','c157'),'John G. Roberts, Jr.','Jane G. Roberts, Jr.'),
    (('c47','c130'),'James Michael Johnson','James David Johnson'),
]:
    for key in pair:
        CASES.extend([(key,good,True),(key,bad,False)])

# Owner reports are transcript-only. Question IDs below are candidate mappings,
# exercised in both banks where an equivalent question exists, never acoustic labels.
REPORTS = [
 ('Broadway to', ['c82']), ('Mexicano', ['c23','c129']),
 ('two two', ['c22','c125','c127']), ('chicken balances', ['c14','c115']),
 ('9 9', ['c39','c153']), ('just diploma', ['c68','c185']),
 ('definition', ['c43','c159']), ('Gavin Nissan', ['c43','c159']),
 ('6 6', ['c19','c122']), ('to send it in the house', ['c17','c119']),
 ('Freda slaves', ['c75','c194']), ('Katie Vance', ['c29','c139']),
 ('to to', ['c22','c125']), ('445', ['c21','c124']),
 ('I changed to the Constitution', ['c4']), ('99', ['c39','c153']),
 ('40 Freddy original colonies', ['c96','c221']),
 ('chicken balances', ['c14','c115']), ('four four', ['c26','c136']),
 ('Americano', ['c23','c129']), ('review loss', ['c37','c150']),
 ('547 rights', ['c85','c213']),
]
CASES += [[qid,text,False] for text,ids in REPORTS for qid in ids]
# Independent booklet fixtures. Each inner list represents ONE concept.
cases=[]
variants = json.loads(Path('tests/uscis-variants.json').read_text(encoding='utf8'))
assert len(variants) == 210  # The other 18 use location or current-official fixtures.
for key,groups in variants.items():
    need={'c9':2,'c36':2,'c51':2,'c55':2,'c64':3,'c100':2,'c110':2,'c148':2,'c165':3,'c167':2,'c169':2,'c181':5,'c226':3}.get(key,1)
    for combo in itertools.combinations(groups,need):
        for parts in itertools.product(*combo):
            cases.append([key,', '.join(parts),True])
for branches in itertools.product(('Legislative','Congress'),('Executive','President'),('Judicial','Courts')):
    cases.append(['c116',', '.join(branches),True])
CASES.extend(cases)
for key in ('c75','c194'):
    for text in ('He preserved the Union','He saved the Union'):
        CASES.append([key,text,True])
    for text in ('He did not preserve the Union','He preserved the Confederacy',
                 'He never saved the Union','He failed to preserve the Union',
                 'He preserved the Union or destroyed it','He preserved the Union and lost it'):
        CASES.append([key,text,False])
CASES += [['c167','Help the nation and serve the nation',False],
          ['c169','Support an issue and oppose a policy',False],
          ['c194','He did not sign the Emancipation Proclamation',False]]
source=Path('index.html').read_text(encoding='utf-8').replace('<head>', '<head><meta name="static-site">')
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page()
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.route('**/*',lambda r:r.fulfill(body=source,content_type='text/html') if r.request.is_navigation_request() else r.abort())
    p.goto('https://study.test/')
    audit=p.evaluate("""({profile,cases})=>{
      // Fixed historical fixture solely for deterministic matching tests.
      civicProfile.answers=profile;applyCivicProfile();
      const all=[...oldCivics,...civics2025], failures=[];
      let accepted=0,rejected=0;
      const verify=(x,v,ok,label)=>{
        if(ok)accepted++;else rejected++;
        if(civGrade(x,v)!==ok)failures.push({id:x.id,answer:v,expected:ok,label});
      };
      for(const x of all){
        const a=hasCurrent(x)?profile[currentKey(x)]:x.a;
        const n=x.version===2025?x.need:required[x.n]||1;
        const variants=n>1?a.map((v,j)=>Array.from({length:n},(_,i)=>a[(j+i)%a.length]).join(', ')):a;
        for(const v of variants)verify(x,v,true,'listed answer');
        verify(x,x.q,false,'spoken question echo')
        verify(x,'I have no idea',false,'unrelated');
        verify(x,'',false,'empty');
        if(n>1&&a.length>=n)verify(x,Array(n).fill(a[0]).join(', '),false,'duplicate');
      }
      verify(items.c106,'the Bill of Rights',false,'title alone');
      verify(items.c106,'The Bill of Rights protects the basic rights of Americans',true,'answer with title');
      for(const [id,v,ok] of cases)verify(items[id],v,ok,'challenge');
      for(const [key,answer] of [[28,'Donald J. Trump'],[40,'John G. Roberts, Jr.'],[47,'James Michael Johnson']]){
        civicProfile.answers[key]=['Another Official'];
        for(const x of all.filter(x=>currentKey(x)===key))verify(x,answer,false,'former officeholder');
      }
      return {questions:all.length,accepted,rejected,failures};
    }""",{"profile":PROFILE,"cases":CASES})
    print(json.dumps(audit,indent=2))
    assert audit['questions']==228
    assert not audit['failures'],audit['failures']
    assert not errors,errors
    b.close()
print('All-bank grading audit passed')
