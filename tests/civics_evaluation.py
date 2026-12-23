"""Offline text controls and speech confirmation behavior. No learner data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

# Each row holds an independent question, valid variants and exclusion controls.
CASES = [
    (1, ['Constitution', 'It is the US Constitution'], ['Not the Constitution', 'Constitution or Congress']),
    (6, ['The right to speak freely'], ['Congress bans freedom of speech', 'Freedom of speech is forbidden']),
    (9, ['Life and liberty'], ['Life and life', 'Life or liberty', 'Life and not liberty']),
    (14, ['Check and balance'], ['Chicken balances', 'Checks and balances or Congress']),
    (15, ['It is the president'], ['The vice president', 'The president and Congress']),
    (16, ['The Congress makes laws'], ['President and Congress','Congress or the president']),
    (18, ['A hundred'], ['100 or 50','not one hundred']),
    (21, ['Four hundred thirty-five', 'Four hundred and thirty-five'], ['445','435 or 445','435 435']),
    (22, ['Two years'], ['Two two', '22','two or three']),
    (26, ['Uh, I believe four years','I would say four'], ['forty','fourteen','four four']),
    (29, ['J.D. Vance'], ['Katie Vance','John Vance']),
    (39, ['Nine','9'], ['Nine nine','99','19','9 9']),
    (56, ['The fifteenth of April'], ['April 15 or April 16', 'April 15 16']),
    (63, ['July the fourth, seventeen seventy-six','The fourth of July, 1776'], ['July 4, 1787','July 4 1776 or 1787']),
    (66, ['Seventeen eighty-seven','Seventeen hundred and eighty seven'], ['1776','1788']),
    (70, ['George Washington','Washington','I believe it was George Washington'], ['George Bush', 'It wasn’t Washington','Washington or Lincoln','John Washington','Washington and Lincoln','Washington state','George Washington was not first']),
    (79, ['Woodrow Wilson'], ['George Wilson','Wilson or Roosevelt']),
    (80, ['FDR','Franklin D. Roosevelt'], ['Theodore Roosevelt','Woodrow Roosevelt']),
    (82, ['World War Two','World War 2','WWII','Second World War'], ['World War One','WWI or WWII','World War II and World War I','World War II was not his war']),
    (99, ['July the fourth'], ['July fourth or fifth','July 4th 1777']),
    (102, ['Constitution'], ['Not the Constitution']),
    (115, ['Check and balance'], ['Chicken balances']),
    (118, ['Congress makes federal laws'], ['The president or Congress']),
    (124, ['Four hundred and thirty five'], ['445','435 or 445']),
    (129, ['Mark Takano'], ['Mark Taccano','Mexicano','Joe Takano']),
    (136, ['Um, I believe four years'], ['forty','four four']),
    (139, ['J.D. Vance'], ['Katie Vance']),
    (153, ['Nine'], ['9 9', '99']),
    (161, ['Gavin Newsom'], ['Gavin Nissan','Definition']),
    (178, ['Thomas Jefferson'], ['George Jefferson','Jefferson and Lincoln']),
    (179, ['July the fourth seventeen seventy six'], ['July fourth 1776 and 1787']),
    (205, ['Franklin Roosevelt'], ['Theodore Roosevelt','Theodore and Franklin Roosevelt']),
    (207, ['General during World War Two'], ['General during World War One']),
]
source = Path(os.getenv('GRADER_SOURCE','index.html')).read_text()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None)
    p = browser.new_page()
    p.route('**/*', lambda r: r.fulfill(body=source,content_type='text/html') if r.request.is_navigation_request() else r.abort())
    p.goto('https://study.test/')
    p.evaluate("""()=>{changeVersion(2008);$('profileZip').value='92508';selectState('CA',false);selectDistrict('39');saveSetup();
      Object.assign(civicProfile.answers,{23:['Mark Takano'],29:['JD Vance'],39:['9'],43:['Gavin Newsom']});applyCivicProfile()}""")
    result = p.evaluate("""cases=>{
      const errors=[], counts=[0,0], yes=[0,0], review=[0,0];
      const start=performance.now();
      for(let pass=0;pass<20;pass++)for(const [id,good,bad] of cases){
        for(const [i,list] of [bad,good].entries())for(const v of list){
          const x=items['c'+id];
          const outcome=typeof evaluateSpeech==='function'?evaluateSpeech(x,v):civGrade(x,v)?'correct':'uncertain';
          if(pass)continue;
          counts[i]++;yes[i]+=Number(outcome==='correct');review[i]+=Number(outcome!=='correct');
          if((outcome==='correct')!==!!i)errors.push([id,v]);
        }
      }
      const ms=(performance.now()-start)/20/(counts[0]+counts[1]);
      for(const [id,good,bad] of cases){
        for(const [i,list] of [bad,good].entries())for(const v of list){
          if(civGrade(items['c'+id],v)!==!!i)errors.push(['typed',id,v]);
        }
      }
      return {counts,yes,review,ms,errors}
    }""",CASES)
    print(result)
    if not os.getenv('GRADER_SOURCE'):
        assert not result['errors']
        assert p.evaluate("soundsClose('linkin','lincoln')")
        for q, text, expected in [
            (194,'He preserved the Union','correct'), (194,'Preserved the Union','correct'),
            (23,'Mark Taccano','uncertain'), (23,'Mexicano','uncertain'),
            (43,'Gavin Nissan','uncertain'), (43,'Definition','uncertain'),
            (29,'Katie Vance','uncertain'), (82,'Broadway to','uncertain'),
            (14,'Chicken balances','uncertain'), (68,'Just diploma','uncertain'),
            (39,'99','uncertain'), (153,'9 9','uncertain'), (125,'two two','uncertain'),
            (70,'Washington or Lincoln','uncertain'), (70,'George Bush','incorrect'),
            (70,"It wasn't Washington",'incorrect'), (9,'Life and life','incorrect'),
            (21,'445','incorrect'), (66,'1776','incorrect'), (82,'World War Two','correct')
        ]:
            got=p.evaluate("([id,v])=>evaluateSpeech(items['c'+id],v)",[q,text])
            assert got==expected,(q,text,got)
        # Replay ambiguous speech, edit it, then confirm a clear error separately.
        p.click('#welcomeContinue')
        p.set_viewport_size({'width':320,'height':700})
        def settle(q,text):
            p.evaluate("""([q,text])=>{
              startNotebook(['c'+q]);
              const session=voiceSession={question:'c'+q,previous:'',committed:'',final:text,interim:''};
              settleVoice(session,true);
            }""",[q,text])
        before=p.evaluate('JSON.stringify(records)')
        settle(14,'Chicken balances')
        assert p.is_visible('#retrySpeech') and p.is_visible('#editSpeech')
        assert 'Checks and balances' not in p.inner_text('#micStatus')
        assert p.inner_text('#check')=='Yes, check answer'
        assert p.evaluate('JSON.stringify(records)')==before
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.click('#editSpeech')
        assert p.evaluate("document.activeElement.id==='answer'")
        p.fill('#answer','Check and balance')
        assert p.is_hidden('#editSpeech') and p.inner_text('#check')=='Check answer'
        assert p.evaluate('JSON.stringify(records)')==before
        p.click('#check')
        assert p.evaluate('checked&&lastOK&&records.c14.attempts===1')
        settle(21,'445')
        assert p.evaluate('!checked&&!records.c21')
        p.click('#check')
        assert p.evaluate('checked&&!lastOK&&records.c21.misses===1')
        settle(82,'World War Two')
        assert p.evaluate('checked&&lastOK&&records.c82.attempts===1')
    browser.close()
