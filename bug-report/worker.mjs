const ORIGIN = 'https://readysetcitizen.github.io';
const SECTIONS = new Set(['homePanel','practicePanel','questionsPanel','notebook','progressPanel','settingsPanel','aboutPanel','Website']);
const HEADERS = {'Access-Control-Allow-Origin': ORIGIN, 'Vary':'Origin', 'Cache-Control':'no-store', 'Content-Type':'application/json; charset=utf-8'};
function response(status, body) { return new Response(JSON.stringify(body), {status, headers: HEADERS}); }
async function readLimited(request) {
  const reader=request.body?.getReader();
  if(!reader) throw Error('empty');
  let size=0; const decoder=new TextDecoder(); let text='';
  try {
    for(;;){const {done,value}=await reader.read(); if(done)break;
      size+=value.byteLength;
      if(size>12000){await reader.cancel();throw Error('large');}
      text+=decoder.decode(value,{stream:true});
    }
    return JSON.parse(text+decoder.decode());
  } finally {reader.releaseLock();}
}
export default {
  async fetch(request, env) {
    if(request.headers.get('Origin')!==ORIGIN) return response(403,{ok:false,error:'Origin not allowed'});
    if(new URL(request.url).pathname!=='/report') return response(404,{ok:false,error:'Not found'});
    if(request.method==='OPTIONS') return new Response(null,{status:204,headers:{...HEADERS,'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type','Access-Control-Max-Age':'600'}});
    if(request.method!=='POST') return response(405,{ok:false,error:'Method not allowed'});
    if(!request.headers.get('Content-Type')?.startsWith('application/json'))return response(415,{ok:false,error:'Invalid content type'});
    let data;
    try {data=await readLimited(request);} catch {return response(400,{ok:false,error:'Invalid request'});}
    if(!data || typeof data!=='object' || Array.isArray(data))return response(400,{ok:false,error:'Invalid request'});
    const {message,section,token}=data;
    if(typeof message!=='string'||message.trim().length<3||message.length>2000||!SECTIONS.has(section)||typeof token!=='string'||!token||token.length>2048)return response(400,{ok:false,error:'Invalid report'});
    if(!env.TURNSTILE_SECRET||!env.DB)return response(503,{ok:false,error:'Reporting unavailable'});
    try {
      const verify=await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify',{method:'POST',body:new URLSearchParams({secret:env.TURNSTILE_SECRET,response:token}),signal:AbortSignal.timeout(8000)});
      if(!verify.ok)return response(503,{ok:false,error:'Verification unavailable'});
      const result=await verify.json();
      if(!result.success||result.hostname!=='readysetcitizen.github.io'||result.action!=='bug_report')return response(400,{ok:false,error:'Verification failed. Try again.'});
      const id=crypto.randomUUID();
      const saved=await env.DB.prepare('INSERT INTO bug_reports (id, created_at, section, message) VALUES (?, ?, ?, ?)').bind(id,new Date().toISOString(),section,message.trim()).run();
      if(!saved.success||saved.meta?.changes!==1)return response(503,{ok:false,error:'Could not save report'});
      return response(201,{ok:true,id});
    } catch {return response(503,{ok:false,error:'Reporting temporarily unavailable. Try again later.'});}
  }
};
