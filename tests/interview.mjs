import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {plan, matches, session} from '../interview/session.mjs';
const bank = JSON.parse(readFileSync('interview/bank.json'));
for (const [value, input, expected] of [
  [true,'Yes.',true],[false,'no!',true],[false,'no, yes',false],
  [2,'two',true],[1,'one or two',false],['Jordan Example','Jordan',false],
  ['1990-04-15','April 15, 1990',true],['1990-04-15','04/15/1990',true],
  ['1990-04-15','04/16/1990',false],['2021-08','August 2021',true]
]) assert.equal(matches(value,input),expected,input);
for (const profile of bank.profiles) {
  for (const [limit,target] of [[10,6],[20,12]]) {
    const items = {c:Array(limit).fill({}),r:[{}],w:[{},{},{}]};
    const steps = plan(bank,profile,false,items,limit);
    const short = plan(bank,profile,true,items,limit);
    assert.equal(short.filter(s=>s.id==='civics').length,3);
    for (const prompt of bank.prompts) {
      const c = prompt.condition;
      assert.equal(steps.includes(prompt),!c || profile[c.field]===c.equals);
      if (!steps.includes(prompt)) assert(!short.includes(prompt));
    }
    for (const correct of [true,false]) {
      const run = session(steps,limit,target);
      while (run.step) run.advance(correct);
      assert.equal(run.counts.attempted,correct ? target : limit-target+1);
      assert.equal(run.counts.tries,correct ? 1 : 3);
    }
    const skipped = session(steps,limit,target);
    while (skipped.step) skipped.advance('skip');
    assert.equal(skipped.counts.skipped,steps.length);
    assert.equal(skipped.counts.attempted,0);
  }
}
console.log('Interview conditions, facts, skips and both stopping rules passed');
