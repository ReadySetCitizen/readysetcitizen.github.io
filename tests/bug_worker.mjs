import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import worker from '../bug-report/worker.mjs';
const origin='https://readysetcitizen.github.io';
const endpoint='https://example.workers.dev/report';
let verification={success:true,hostname:'readysetcitizen.github.io',action:'bug_report'}, fail=false;
const db=new DatabaseSync(':memory:');
db.exec(readFileSync(new URL('../bug-report/schema.sql',import.meta.url),'utf8'));
// Reapplying the additive migration must preserve existing reports.
db.exec(readFileSync(new URL('../bug-report/abuse-migration.sql',import.meta.url),'utf8'));
const realNow=Date.now;let now=Date.UTC(2026,11,13);Date.now=()=>now;
const count=table=>db.prepare('SELECT COUNT(*) AS n FROM '+table).get().n;
const writes=()=>db.prepare('SELECT * FROM bug_reports').all();
globalThis.fetch=async()=>Response.json(verification);
const env={TURNSTILE_SECRET:'test-only',DB:{
  prepare(sql){return {bind(...args){return {sql,args}}};},
  async batch(statements){
    db.exec('BEGIN');
    try {
      const results=statements.map(({sql,args},i)=>{
        if(fail&&i===2)throw Error('Mock database failure');
        return {success:true,meta:{changes:Number(db.prepare(sql).run(...args).changes)}};
      });
      db.exec('COMMIT');return results;
    } catch(error){db.exec('ROLLBACK');throw error;}
  }
}};
const valid={message:'Synthetic test only',section:'homePanel',token:'mock-token'};
const call=(opts={},e=env)=>worker.fetch(new Request(opts.url||endpoint,{method:opts.method||'POST',headers:{Origin:opts.origin||origin,'Content-Type':opts.type||'application/json',...(opts.noIP?{}:{'CF-Connecting-IP':opts.ip||'192.0.2.1'})},...(!['GET','OPTIONS'].includes(opts.method)?{body:opts.raw??JSON.stringify(opts.data??valid)}:{})}),e);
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
assert.equal(count('bug_reports'),0);assert.equal(count('bug_report_limits'),0);
const result=await call();assert.equal(result.status,201);assert.equal((await result.json()).ok,true);assert.equal(writes().length,1);assert.equal(writes()[0].section,valid.section);assert.equal(writes()[0].message,valid.message);
assert.equal((await call({noIP:true})).status,503);
assert.equal((await call({data:{...valid,message:'  SYNTHETIC   TEST ONLY  '}})).status,429);
assert.equal(count('bug_reports'),1);
assert.equal((await call({ip:'192.0.2.2'})).status,201);
const send=(message,ip='192.0.2.1')=>call({ip,data:{...valid,message}});
// Different messages from the same IP must also respect the two-minute cooldown.
const limited=await send('Second report');
assert.equal(limited.status,429);
assert.equal(limited.headers.get('Retry-After'),'120');
assert.equal(count('bug_reports'),2);
assert.equal(count('bug_report_limits'),2);
now+=119999;
assert.equal((await send('Second report')).status,429);
now+=1;
assert.equal((await send('Second report')).status,201);
// The duplicate window is longer than the cooldown and normalizes case/whitespace.
now+=120000;
assert.equal((await send('  SYNTHETIC   TEST ONLY  ')).status,429);
now+=359999;
assert.equal((await send(valid.message)).status,429);
now+=1;
assert.equal((await send(valid.message)).status,201);
for(let i=0;i<17;i++){now+=120000;assert.equal((await send('Daily test '+i)).status,201);}
now+=120000;
assert.equal((await send('Over daily limit')).status,429);
assert.equal(count('bug_report_limits'),21);
const ledger=db.prepare('SELECT * FROM bug_report_limits').all();
assert.ok(ledger.every(r=>/^[0-9a-f]{64}$/.test(r.client_key)&&/^[0-9a-f]{64}$/.test(r.message_key)));
assert.ok(!JSON.stringify(ledger).includes('192.0.2.'));
assert.ok(!JSON.stringify(ledger).includes(valid.message));
now+=86400001;
assert.equal((await send('After expiry')).status,201);
assert.equal(count('bug_report_limits'),1);
assert.equal(count('bug_reports'),22);
db.exec(readFileSync(new URL('../bug-report/abuse-migration.sql',import.meta.url),'utf8'));
assert.equal(count('bug_reports'),22);
// Deleting a report in the admin UI does not bypass the quota ledger.
db.exec("DELETE FROM bug_reports WHERE message='After expiry'");
assert.equal((await send('After expiry')).status,429);
assert.equal((await send('Different report after admin deletion')).status,429);
Date.now=realNow;db.close();
console.log('Worker validation, transactional SQLite quotas, duplicates, expiry, rollback, privacy and migration passed.');
