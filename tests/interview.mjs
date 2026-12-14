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

import {conversationPlan, fact, opensBranch, request} from '../interview/conversation.mjs';
for (const [text,kind] of [
  ['Could you please say that again?', 'repeat'],['Sorry, repeat that please.', 'repeat'],
  ['Please slow down','slow'],['Can you say that more slowly?', 'slow'],
  ["I don't understand",'rephrase'],['What do you mean?', 'rephrase'],
  ['I said slower yesterday',null],['No, I did not repeat that.',null]
]) assert.equal(request(text),kind,text);
assert(fact('Jordan Example','My name is Jordan Example.', 'name'));
assert(!fact('Canada','I work at Canada','birth_country'));
assert(!fact(true,'yes, but no'));
assert(fact(false,'No, I did not.'));
assert(fact('Married',"I'm married.",'marital_status'));

for (const profile of bank.profiles) {
  for (const mode of ['realistic','challenging','application','english']) {
    for (const limit of [10,20]) {
      for (const short of [true,false]) {
        const study = ['realistic','challenging'].includes(mode);
        const items = {c:Array(limit).fill({}),r:[{}],w:[{},{},{}]};
        const steps = conversationPlan(bank,profile,short,items,limit,mode);
        assert.equal(steps[0].id,'greeting-01');
        assert.equal(steps.at(-1).id,'closing-02');
        assert.equal(steps.filter(s=>s.id==='civics').length,study ? short ? 3 : limit : 0);
        assert.equal(steps.some(s=>s.alternate),mode==='challenging');
        for (const answer of [true,false,'skip']) {
          const run = session(steps,limit,limit*.6);
          const seen = new Set();
          while (run.step) {
            const s = run.step;
            if (s.parent) assert(seen.has(s.parent));
            seen.add(s.id);
            run.advance(answer,opensBranch(s,profile,answer===true,answer===true ? 2 : 0));
          }
          assert.equal(seen.has('travel-02'),profile.traveled && answer===true);
          assert.equal(seen.has('family-05'),mode!=='english' && profile.marital_status==='Married' && answer===true);
          assert.equal(seen.has('clarification-02'),answer===true);
          if (mode!=='english') assert.equal(seen.has('identity-08'),profile.other_names && answer===true);
          if (study && answer!=='skip') assert.equal(run.counts.attempted,short ? 3 : answer ? limit*.6 : limit*.4+1);
        }
      }
    }
  }
}
console.log('Conversation requests, phrasing and 144 profile, mode, length, exam and answer paths passed');
