// Test the worker's capture and retry decisions without downloading any model.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const worker = readFileSync('local-speech/worker.js', 'utf8');
async function recognize(first, engine='moonshine', seconds=4) {
  const lengths = [];
  let reply;
  const context = vm.createContext({
    URL, Float32Array, self: {fetch},
    location: {href: 'https://example.org/worker.js?engine='+engine},
    postMessage: result => { reply = result },
    async fakeModel(samples) {
      lengths.push(samples.length);
      return {text: lengths.length === 1 ? first : 'second pass'};
    }
  });
  vm.runInContext(worker+'\nmodel=fakeModel; device="wasm";', context);
  const audio = new Float32Array(16000*seconds);
  for(let i=4000; i<audio.length-4000; i++) audio[i]=.2*Math.sin(i/12);
  await context.self.onmessage({data:{audio}});
  assert.equal(reply.error, undefined);
  return {reply,lengths};
}

for(const first of ['', 'word '.repeat(25)]) {
  const {reply,lengths} = await recognize(first);
  assert.equal(reply.text,'second pass');
  assert.equal(reply.reviewOnly,true);
  assert.equal(lengths.length,2);
  assert.equal(lengths[0]-lengths[1],6400);
}
const short = await recognize('', 'moonshine', 1);
assert.equal(short.lengths[1]-short.lengths[0],16000);
assert.equal(short.reply.reviewOnly,true);
const normal = await recognize('first pass');
assert.equal(normal.reply.text,'first pass');
assert.equal(normal.reply.reviewOnly,false);
assert.equal(normal.lengths.length,1);
assert.equal((await recognize('', 'whisper')).lengths.length,1);
