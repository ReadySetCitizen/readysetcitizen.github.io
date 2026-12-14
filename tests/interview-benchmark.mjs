// Offline synthetic comparison only. No classifier or examples ship to the browser.
import {request} from '../interview/conversation.mjs';
import {performance} from 'node:perf_hooks';

const samples = {
  repeat:['repeat the question','say that again','i missed that','could you repeat that'],
  slow:['slow down','speak more slowly','say that slower'],
  rephrase:['what do you mean','rephrase the question','say that another way']
};
const cases = {
  repeat:['Please repeat','Sorry, could you repeat that?','Say it again please','Pardon me','I missed that last part','One more time'],
  slow:['Please slow down','More slowly','Can you say that more slowly?','A little slower please','Slower','Please speak more slowly'],
  rephrase:['I do not understand','What do you mean?','Could you rephrase that?','Can you say it differently?','Use simpler words','Please explain that'],
  answer:['Yes','I am married','I work at a school','I missed that bus','I did not say that','I repeat the question at school','No need to slow down','I understand','I have no questions','Yes I did','I can speak more slowly','I do know what you mean']
};
const words = s=>new Set(s.toLowerCase().match(/[a-z]+/g));
const model = Object.entries(samples).flatMap(([intent,texts])=>texts.map(s=>[intent,words(s)]));
function hybrid(text) {
  const command = request(text);
  if (command) return command;
  const terms = words(text);
  let best = .65, result = null;
  for (const [intent,example] of model) {
    const hits = [...example].filter(w=>terms.has(w)).length;
    const score = hits / Math.sqrt(terms.size*example.size);
    if (score > best) { best = score; result = intent; }
  }
  return result;
}
const trials = Object.entries(cases).flatMap(([intent,texts])=>texts.map(s=>[s,intent]));
for (const method of [request,hybrid]) {
  let correct = 0, falseCommands = 0;
  for (const [text,expected] of trials) {
    const actual = method(text) || 'answer';
    if (actual===expected) correct++;
    else if (expected==='answer') falseCommands++;
  }
  const times = [];
  for (let i=0;i<1000;i++) {
    const start = performance.now();
    for (const [text] of trials) method(text);
    times.push((performance.now()-start)*1000/trials.length);
  }
  const p95 = times.sort((a,b)=>a-b)[949];
  console.log(method.name,{correct,total:trials.length,falseCommands,p95BatchMeanMicroseconds:p95.toFixed(2)});
}
console.log('Extra sample bytes',Buffer.byteLength(JSON.stringify(samples)));
