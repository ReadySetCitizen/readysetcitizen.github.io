const ORIGIN = 'https://readysetcitizen.github.io';
const SECTIONS = new Set(['homePanel','practicePanel','questionsPanel','notebook','progressPanel','settingsPanel','aboutPanel','Website']);
const HEADERS = {'Access-Control-Allow-Origin': ORIGIN, 'Vary':'Origin', 'Cache-Control':'no-store', 'Content-Type':'application/json; charset=utf-8'};
const MINUTE = 60000, DAY = 86400000, REPORT_COOLDOWN = 2 * MINUTE;
const encoder = new TextEncoder();
function response(status, body, extra={}) { return new Response(JSON.stringify(body), {status, headers: {...HEADERS,...extra}}); }
async function fingerprint(key, value) {
  const bytes = await crypto.subtle.sign('HMAC',key,encoder.encode(value));
  return Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('');
}
async function saveReport(env, ip, section, message) {
  // Domain-separate abuse fingerprints from other uses of the existing secret.
  // The IP is taken only from Cloudflare's edge header, never the request body.
  const key=await crypto.subtle.importKey('raw',encoder.encode(env.TURNSTILE_SECRET),{name:'HMAC',hash:'SHA-256'},false,['sign']);
  const client=await fingerprint(key,'readysetcitizen:abuse:client:v1:'+ip);
  const normalized=message.normalize('NFKC').toLowerCase().replace(/\s+/gu,' ').trim();
  const duplicate=await fingerprint(key,'readysetcitizen:abuse:message:v1:'+client+':'+normalized);
  const id=crypto.randomUUID(), now=Date.now();
  // D1 batch is a single transaction: concurrent requests cannot race past the limits.
  const results=await env.DB.batch([
    env.DB.prepare('DELETE FROM bug_report_limits WHERE created_ms <= ?').bind(now-DAY),
    env.DB.prepare(`INSERT INTO bug_report_limits (report_id,client_key,message_key,created_ms)
      SELECT ?,?,?,?
      WHERE NOT EXISTS (SELECT 1 FROM bug_report_limits WHERE client_key=? AND created_ms>?)
        AND (SELECT COUNT(*) FROM bug_report_limits WHERE client_key=? AND created_ms>?) < 20
        AND NOT EXISTS (SELECT 1 FROM bug_report_limits WHERE client_key=? AND message_key=? AND created_ms>?)`)
      .bind(id,client,duplicate,now,client,now-REPORT_COOLDOWN,client,now-DAY,client,duplicate,now-10*MINUTE),
    env.DB.prepare(`INSERT INTO bug_reports (id,created_at,section,message)
      SELECT ?,?,?,? WHERE EXISTS (SELECT 1 FROM bug_report_limits WHERE report_id=?)`)
      .bind(id,new Date(now).toISOString(),section,message,id)
  ]);
  if(results.some(r=>!r.success))return response(503,{ok:false,error:'Could not save report'});
  if(results[1].meta?.changes===0&&results[2].meta?.changes===0)
    return response(429,{ok:false,error:'Too many or repeated reports. Please try later.'},{'Retry-After':'120'});
  if(results[1].meta?.changes!==1||results[2].meta?.changes!==1)
    return response(503,{ok:false,error:'Could not save report'});
  return response(201,{ok:true,id});
}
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
      const ip=request.headers.get('CF-Connecting-IP');
      if(!ip||ip.length>64)return response(503,{ok:false,error:'Reporting unavailable'});
      return await saveReport(env,ip,section,message.trim());
    } catch {return response(503,{ok:false,error:'Reporting temporarily unavailable. Try again later.'});}
  }
};
