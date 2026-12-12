"""Read-only public officeholder sources; no home address or user records sent."""
from urllib.request import Request, urlopen
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import re, xml.etree.ElementTree as ET
SOURCES={'house':'https://www.house.gov/representatives','senate':'https://www.senate.gov/general/contact_information/senators_cfm.xml','governor':'https://www.nga.org/governors/','federal':'https://www.uscis.gov/citizenship/testupdates'}
class Page(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.lines=[]; self.rows=[]; self.row=None; self.cell=None; self.buf=[]; self.skip=0
    def flush(self):
        t=' '.join(' '.join(self.buf).split()); self.buf=[]
        if t:self.lines.append(t)
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'): self.skip+=1
        if self.skip:return
        if tag in ('p','li','h1','h2','h3','h4','h5','br','div','tr','td','th'):self.flush()
        if tag=='tr':self.row=[]
        if tag in ('td','th') and self.row is not None:self.cell=[]
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip=max(0,self.skip-1);return
        if self.skip:return
        if tag in ('td','th') and self.cell is not None:
            self.row.append(' '.join(' '.join(self.cell).split()));self.cell=None
        if tag=='tr' and self.row is not None:self.rows.append(self.row);self.row=None
        if tag in ('p','li','h1','h2','h3','h4','h5','div','tr','td','th'):self.flush()
    def handle_data(self,data):
        if self.skip:return
        self.buf.append(data)
        if self.cell is not None:self.cell.append(data)
def fetch(k):
    with urlopen(Request(SOURCES[k],headers={'User-Agent':'Mozilla/5.0 CitizenshipStudy/1.0','Accept':'text/html,application/xml,*/*'}),timeout=9) as r:
        data=r.read(4000001)
        if len(data)>4000000:raise ValueError('Response too large')
        return data

def page(data):
    p=Page();p.feed(data.decode('utf-8','replace'));p.flush();return p

def senate(data,state):
    root=ET.fromstring(data);out=[]
    for m in root.findall('.//member'):
        if m.findtext('state')==state[0]:
            n=' '.join(filter(None,[m.findtext('first_name'),m.findtext('last_name')])).strip()
            if n:out.append(n)
    if len(out)!=2:raise ValueError('Two senators not found')
    return out

def governor(data,state):
    p=page(data)
    for t in p.lines:
        m=re.fullmatch(re.escape(state[1])+r'\s+Gov\.\s+(.{3,65})',t,re.I)
        if m:return m.group(1).strip()
    raise ValueError('Governor not recognized')

def federal(data,state):
    # Only accept short answer lines immediately following an exact question.
    p=page(data); out={}; questions={28:'What is the name of the President of the United States now?',29:'What is the name of the Vice President of the United States now?',39:'How many justices are on the Supreme Court?',40:'Who is the Chief Justice of the United States now?',46:'What is the political party of the President now?',47:'What is the name of the Speaker of the House of Representatives now?'}
    for n,q in questions.items():
        for i,line in enumerate(p.lines[:-1]):
            if re.sub(r'^\d+\.\s*','',line).strip(' *')!=q:continue
            for candidate in p.lines[i+1:i+4]:
                candidate=candidate.strip(' •▪*\t');candidate=re.sub(r'^(?:Answer:\s*)','',candidate,flags=re.I)
                if n==39 and re.fullmatch(r'(?:nine\s*\(9\)|9|nine|\d{1,2})',candidate,re.I):out[str(n)]=str(int(re.search(r'\d+',candidate).group())) if re.search(r'\d+',candidate) else '9';break
                if n==46 and re.fullmatch(r'(?:Republican|Democratic|Independent)(?: (?:Party|\(Party\)))?',candidate,re.I):out[str(n)]=candidate.replace('(Party)','Party');break
                if n not in (39,46) and re.fullmatch(r"[A-Z][\w.’'\-]*(?: [A-Z][\w.’'\-]*){1,5}",candidate) and not re.search(r'\b(Visit|United States|Test|Question|Answer|President|Speaker|Chief Justice)\b',candidate):out[str(n)]=candidate;break
            if str(n) in out:break
    if not out:raise ValueError('No current answers recognized on USCIS page')
    return out

# Directory rows have district and member cells under a state heading. Preserve
# the state context and require the entire delegation before accepting updates.
import json
from pathlib import Path
STATES=json.loads((Path(__file__).parent/'states.json').read_text())
COUNTS=dict(zip(STATES,[7,1,9,4,52,8,5,1,28,14,2,2,17,9,4,4,6,6,2,8,9,13,8,4,8,2,3,4,2,12,3,26,14,1,15,5,6,17,2,7,1,9,38,4,1,11,10,2,8,1]))
def house(data,state):
    p=page(data); out={}; section=None
    all_sections=set(STATES.values())|{'American Samoa','District of Columbia','Guam','Northern Mariana Islands','Puerto Rico','Virgin Islands','U.S. Virgin Islands'}
    # State header is emitted separately from each table cell.
    for i,line in enumerate(p.lines[:-1]):
        if line in all_sections:section=line;continue
        if section!=state[1]:continue
        m=re.fullmatch(r'(\d+)(?:st|nd|rd|th)?',line,re.I)
        at=re.fullmatch(r'At[ -]Large',line,re.I)
        if not (m or at):continue
        d=str(int(m.group(1))) if m else '0'
        raw=p.lines[i+1].strip()
        if re.search(r'\bvacan(?:t|cy)\b',raw,re.I) or re.search(r'\bvacan(?:t|cy)\b',p.lines[i+2] if i+2<len(p.lines) else '',re.I):out[d]='';continue
        if re.fullmatch(r"[\w .’'\-]+,\s+[\w .’'\-]+",raw):
            last,first=raw.split(',',1);out[d]=first.strip()+' '+last.strip()
    expected={'0'} if COUNTS[state[0]]==1 else {str(i) for i in range(1,COUNTS[state[0]]+1)}
    if set(out)==expected:return out
    raise ValueError("House directory incomplete or unrecognized")

def house_fallback(state):
    expected={'0'} if COUNTS[state[0]]==1 else {str(i) for i in range(1,COUNTS[state[0]]+1)}
    # Backup structured public dataset for a changed directory layout.
    with urlopen(Request('https://unitedstates.github.io/congress-legislators/legislators-current.json',headers={'User-Agent':'CitizenshipStudio/8.6'}),timeout=9) as r:
        members=json.loads(r.read(4000000))
    out={};today=datetime.now(timezone.utc).date().isoformat()
    for person in members:
        for t in person.get('terms',[]):
            if t.get('type')!='rep' or t.get('state')!=state[0] or not t.get('start','')<=today<t.get('end',''):continue
            name=person.get('name',{}); d=str(t.get('district',-1)); name=name.get('official_full') or ' '.join(filter(None,[name.get('first'),name.get('last')]))
            if d in expected and name:out[d]=name
    if not out or not set(out)<=expected:raise ValueError('District directory unavailable')
    # Absence is not proof of vacancy. Keep absent names unspecified.
    return out

def parse_zip(data):
    p=page(data); matches=[]
    names=sorted(STATES.items(),key=lambda kv:-len(kv[1]))
    for i,line in enumerate(p.lines):
        for code,name in names:
            m=re.fullmatch(re.escape(name)+r'\s+District\s+(\d+|At[ -]Large)',line,re.I)
            if m:
                district='0' if not m.group(1).isdigit() else str(int(m.group(1)))
                # House result lists name, party, then district.
                prev=p.lines[max(0,i-4):i]; member=''
                for j in range(len(prev)-1,-1,-1):
                    if re.fullmatch(r'(Democrat(?:ic)?|Republican|Independent)(?: Party)?',prev[j],re.I) and j>0:member=prev[j-1];break
                matches.append({'state':code,'district':district,'name':member});break
    if not matches:
        for i,line in enumerate(p.lines):
            for code,name in names:
                m=re.search(r'\b(?:the )?(\d+)(?:st|nd|rd|th)?\s+Congressional district of '+re.escape(name)+r'\b',line,re.I)
                at=re.search(r'\bAt[ -]Large Congressional district of '+re.escape(name)+r'\b',line,re.I)
                if not (m or at):continue
                district=str(int(m.group(1))) if m else '0';member=''
                for j in range(i+1,min(i+12,len(p.lines))):
                    if re.fullmatch(r'(Democrat(?:ic)?|Republican|Independent)(?: Party)?',p.lines[j],re.I) and j>0:member=p.lines[j-1];break
                matches.append({'state':code,'district':district,'name':member});break
    return list({(m['state'],m['district']):m for m in matches}.values())

def lookup_zip(z):
    if not re.fullmatch(r'\d{5}',z):raise ValueError('Enter five ZIP digits')
    url='https://ziplook.house.gov/htbin/findrep_house?ZIP='+z
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 CitizenshipStudio/8.6'}),timeout=12) as r:data=r.read(2000000)
    matches=parse_zip(data)
    if not matches:raise ValueError('House.gov returned no recognizable state district. Use the official address lookup.')
    return {'matches':matches,'source':'House.gov','checkedAt':datetime.now(timezone.utc).isoformat()}

# Try the alternate official USCIS URL when the redirect or page layout fails.
def refresh(code,name,feeds=None):
    state=(code,name); result={'checkedAt':datetime.now(timezone.utc).isoformat(),'data':{},'errors':{},'sources':{}}
    def one(k):
        try:
            raw = fetch(k) if feeds is None else feeds[k]
            if not raw:raise ValueError('Directory unavailable')
            data=globals()[k](raw,state)
            return k,data,None,{'house':'U.S. House','senate':'U.S. Senate','governor':'National Governors Association','federal':'USCIS'}[k]
        except Exception as exc:
            if feeds is None and k=='house':
                try:
                    d=house_fallback(state)
                    return k,d,None,'Congress Legislators public directory (fallback)'
                except Exception:pass
            if feeds is None and k=='federal':
                try:
                    url='https://www.uscis.gov/citizenship/find-study-materials-and-resources/check-for-test-updates'
                    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 CitizenshipStudio/8.6'}),timeout=9) as r:d=federal(r.read(4000000),state)
                    return k,d,None,'USCIS'
                except Exception:pass
            return k,None,str(exc)[:180],None
    with ThreadPoolExecutor(max_workers=4) as pool:
        for k,v,e,src in pool.map(one,SOURCES):
            if e:result['errors'][k]=e
            else:
                result['data'][k]=v;result['sources'][k]=src
                if k=='federal' and len(v)<6:result['errors'][k]='Some federal answers were not recognized; retaining their previous values.'
                if k=='house' and len(v)<COUNTS[code]:result['errors'][k]='Some district names are missing; verify missing seats on House.gov.'
    return result
