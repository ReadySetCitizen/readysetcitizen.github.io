import assert from 'node:assert/strict';
import worker from '../bug-report/worker.mjs';
const origin='https://readysetcitizen.github.io';
const endpoint='https://example.workers.dev/report';
let verification={success:true,hostname:'readysetcitizen.github.io',action:'bug_report'}, writes=[], fail=false;
globalThis.fetch=async()=>Response.json(verification);
const env={TURNSTILE_SECRET:'test-only',DB:{prepare(sql){assert.match(sql,/INSERT INTO bug_reports/);return {bind(...args){return {async run(){if(fail)throw Error('Mock offline');writes.push(args);return {success:true,meta:{changes:1}}}}}}}}};
const valid={message:'Synthetic test only',section:'homePanel',token:'mock-token'};
const call=(opts={},e=env)=>worker.fetch(new Request(opts.url||endpoint,{method:opts.method||'POST',headers:{Origin:opts.origin||origin,'Content-Type':opts.type||'application/json'},...(!['GET','OPTIONS'].includes(opts.method)?{body:opts.raw??JSON.stringify(opts.data??valid)}:{})}),e);
const checks=[
[{origin:'https://other.example'},403],[{method:'GET'},405],[{url:'https://example.workers.dev/'},404],
[{method:'OPTIONS'},204],[{type:'text/plain'},415],[{raw:'{'},400],[{raw:'x'.repeat(12001)},400],
[{data:{...valid,section:'invalid'}},400],[{data:{...valid,token:''}},400],[{data:{...valid,message:' a '}},400]];
for(const [opts,status] of checks) assert.equal((await call(opts)).status,status);
for(const overrides of [{success:false},{action:'wrong'},{hostname:'other.example'}]){
  const prior=verification;verification={...prior,...overrides};assert.equal((await call()).status,400);verification=prior;
}
assert.equal((await call({},{})).status,503);
fail=true;assert.equal((await call()).status,503);fail=false;
assert.equal(writes.length,0);
const result=await call();assert.equal(result.status,201);assert.equal((await result.json()).ok,true);assert.equal(writes.length,1);assert.equal(writes[0][2],valid.section);assert.equal(writes[0][3],valid.message);
console.log('16 offline Worker cases passed; only a verified report was inserted.');
