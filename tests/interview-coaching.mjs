import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {coaching,coachAnswer} from '../interview/coaching.mjs';
const bank=JSON.parse(readFileSync(new URL('../interview/bank.json',import.meta.url)));
const profile=bank.profiles[0], byId=id=>bank.prompts.find(p=>p.id===id);
const check=(id,input,expected)=>assert.equal(coachAnswer(byId(id),profile,input).status,expected,id+': '+input);
for(const p of bank.prompts.filter(p=>p.mode!=='profile')){
  assert.ok(coaching[p.id]?.examples.length,p.id);
  const out=coachAnswer(p,profile,'purple refrigerator 89');
  assert.notEqual(out.status,'matched',p.id);
  assert.ok(out.examples.length,p.id);
}
for(const [id,input,expected] of [
 ['greeting-01',"I'm fine, thank you.",'matched'],
 ['greeting-01','Good morning. I am doing well, thank you.','matched'],
 ['greeting-01','I am nervous','matched'],
 ['greeting-01','purple refrigerator','review'],
 ['greeting-01','I am not good at all','review'],
 ['oath-01','Yes, I do.','matched'],
 ['oath-01','YES I DO','matched'],
 ['oath-01','Yes','retry'],
 ['oath-01','No, I do not','retry'],
 ['oath-01','Yes I do not','retry'],
 ['oath-01','Yes I do but I will lie','retry'],
 ['identity-01','My name is '+profile.name,'matched'],
 ['identity-01',profile.name.split(' ')[0],'matched'],
 ['identity-01','Another Name','review'],
 ['eligibility_language-05','Following the law','matched'],
 ['eligibility_language-05','Not following the law','review'],
 ['eligibility_language-01','Yes, I have.','matched'],
 ['eligibility_language-01','No, I have not.','matched'],
 ['eligibility_language-01','Yes I have but no','review'],
 ['eligibility_language-04','Yes, I do.','matched'],
 ['eligibility_language-04','No, I do not.','matched']
])check(id,input,expected);
assert.equal(coachAnswer({item:{q:'test'}},profile,'x'),null);
console.log('Interview coaching: all '+Object.keys(coaching).length+' non-profile prompts have examples; fixed phrase, greetings, names, meanings and yes/no safety passed');
