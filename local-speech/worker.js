// Only static, integrity-checked resources enter this worker.
const base=new URL('./',location.href);
const moon=new URL(location.href).searchParams.get('engine')==='moonshine';
const folder=moon?new URL('moonshine/',base):base;
const request=self.fetch.bind(self);
let model, device, library;
async function load(cacheOnly){
 const response=await request(new URL('assets.json',folder),{cache:'no-store'});
 if(!response.ok)throw Error('Missing manifest');
 const files=await response.json();
 const total=Object.values(files).reduce((n,[size])=>n+size,0);
 let loaded=0,cache;
 try{cache=await caches.open(moon?'rsc-moonshine-v1':'rsc-whisper-base-en-v1')}catch{}
 const blobs=new Map();
 for(const [name,[size,hash]] of Object.entries(files)){
  const url=new URL(name,/\.(m?js|wasm)$/.test(name)?base:folder);
  if(!url.href.startsWith(base.href))throw Error('Invalid asset');
  const key=url.href+'?sha256='+hash;
  let res;
  try{res=await cache?.match(key)}catch{}
  const cached=!!res;
  if(cacheOnly&&!cached)throw Error("Saved model incomplete");
  res??=await request(url,{redirect:'error',credentials:'omit'});
  if(!res.ok)throw Error('Unavailable asset');
  const reader=res.body.getReader(),bytes=new Uint8Array(size);
  let offset=0,percent=-1;
  while(true){
   const {done,value}=await reader.read();
   if(done)break;
   bytes.set(value,offset);offset+=value.length;
   const next=Math.floor(100*(loaded+offset)/total);
   if(next!==percent)postMessage({progress:percent=next});
  }
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
  if(offset!==size||digest!==hash){
   await cache?.delete(key);
   throw Error('Integrity failure');
  }
  const type=name.endsWith('js')?'text/javascript':name.endsWith('wasm')?'application/wasm':'application/octet-stream';
  const blob=new Blob([bytes],{type});
  if(!cached)try{await cache?.put(key,new Response(blob))}catch{}
  blobs.set(name,blob);loaded+=size;
 }
 const objectURL=name=>URL.createObjectURL(blobs.get(name));
 const ort='ort-wasm-simd-threaded.jsep.';
 const wasm=objectURL(ort+'wasm'),mjs=objectURL(ort+'mjs');
 self.fetch=async input=>{
  const url=new URL(input.url||input,base);
  if(url.href===wasm)return request(wasm);
  const file=url.href.startsWith(base.href)&&blobs.get(url.href.slice(base.href.length));
  if(!file)throw Error('Unexpected model request '+url.pathname);
  return new Response(file,{headers:{'Content-Length':String(file.size)}});
 };
 library=await import(objectURL('transformers.min.js'));
 const {env}=library;
 env.allowLocalModels=true;env.allowRemoteModels=false;env.localModelPath=new URL('../',base).href;
 env.useBrowserCache=false;env.useFS=false;
 Object.assign(env.backends.onnx.wasm,{numThreads:1,proxy:false,wasmPaths:{wasm,mjs}});
}
async function init(target){
 device=target;
 model=await library.pipeline('automatic-speech-recognition','local-speech',{device,dtype:'q8'});
}
async function transcribe(audio){
 const output=await model(audio,{max_new_tokens:40,do_sample:false});
 const text=output.text.trim();
 // This experiment uses brief phrases. Discard runaway decoding, never infer the answer.
 if(text.length>128||text.split(/\s+/).length>20||/[a-z]{3}[A-Z][a-z]+[A-Z]/.test(text))return null;
 return text;
}
self.onmessage=async ({data})=>{
 try{
  if(data.init){
   await load(data.cacheOnly);
   if(data.gpu&&navigator.gpu){
    try{await init('webgpu')}catch{await init('wasm')}
   }else await init('wasm');
   postMessage({ready:device});return;
  }
  const audio=data.audio;
  if(!(audio instanceof Float32Array)||audio.length>256000)throw Error('Invalid input');
  // Measure variation rather than DC bias. Estimate the quiet floor before boosting.
  // Remove DC and low rumble before measuring speech (70 Hz high-pass at 16 kHz).
  let previous=0,filtered=0;
  for(let i=0;i<audio.length;i++){
   const x=audio[i];
   filtered=.973*(filtered+x-previous);previous=x;
   audio[i]=filtered;
  }
  const levels=[];
  for(let i=0;i+320<=audio.length;i+=320){
   let sum=0,power=0;
   for(let j=i;j<i+320;j++){sum+=audio[j];power+=audio[j]**2}
   levels.push(Math.sqrt(Math.max(0,power/320-(sum/320)**2)));
  }
  const frames=levels.slice();
  levels.sort((a,b)=>a-b);
  const floor=levels[Math.floor(levels.length*.1)]||0;
  const peak=levels.at(-1)||0;
  const sustained=levels.at(-3)||0;
  if(sustained<.00008||sustained<floor*1.45){
   postMessage({text:'',device,captureError:peak<.00001?'silent':'weak'});return;
  }
  // Keep 300 ms of context around speech. Preserve gaps and quiet consonants.
  const threshold=Math.max(floor*1.4,sustained*.025);
  const first=frames.findIndex(v=>v>=threshold);
  let last=frames.length-1;
  while(last>first&&frames[last]<threshold)last--;
  const clip=audio.subarray(Math.max(0,first-15)*320,(last+16)*320);
  // Only the experimental V2 frontend needs complete 5 ms frames.
  const length=new URL(location.href).searchParams.has('v2')?Math.ceil(clip.length/80)*80:clip.length;
  let samples=new Float32Array(Math.max(16000,length+6400));
  const gain=Math.min(128,Math.max(1,.05/sustained));
  for(let i=0;i<clip.length;i++)samples[i+3200]=Math.max(-1,Math.min(1,clip[i]*gain));
  // Short utterances are sensitive to their position in Moonshine's
  // input. Align on the first above-threshold sample near the voiced
  // frames. Preserve quiet consonants and avoid arbitrary leading silence.
  if(moon&&last-first<100){
   const left=Math.max(0,(first-3)*320);
   const region=audio.subarray(left,(last+4)*320);
   const onset=left+Math.max(0,region.findIndex(v=>Math.abs(v)>threshold));
   const end=left+region.findLastIndex(v=>Math.abs(v)>threshold);
   const offset=1920;
   const aligned=new Float32Array(Math.max(16000,end-onset+offset+4000));
   for(let j=-1120;j<end-onset+2400;j++){
    aligned[j+offset]=Math.max(-1,Math.min(1,(audio[onset+j]||0)*gain));
   }
   samples=aligned;
   if(data.diagnose){
    const variants=[];
    for(const pad of [80,120,160,200,240,300,400,500]){
     const trial=new Float32Array(Math.max(16000,end-onset+pad*16+4000));
     for(let j=-1120;j<end-onset+2400;j++)trial[j+pad*16]=(audio[onset+j]||0)*gain;
     variants.push(await transcribe(trial));
    }
    console.log('SYNTHETIC',JSON.stringify(variants));
   }
  }
  let text;
  try{text=await transcribe(samples);if(text===null&&device==='webgpu')throw Error('GPU output')}catch(e){
   if(device!=='webgpu')throw e;
   await init('wasm');text=await transcribe(samples);
  }
  // Only retry empty, short Moonshine results. Change silence margins,
  // never the words or pitch. The retry is for manual review only.
  let reviewOnly=false;
  if(moon&&text===''&&clip.length<=32000){
   const padded=new Float32Array(samples.length+16000);
   padded.set(samples,8000);
   text=await transcribe(padded);
   reviewOnly=true;
  }
  postMessage({text:text||'',device,reviewOnly,reason:text===null?'Unreliable output discarded. Please retry.':''});
 }catch(error){
  postMessage({error:error.message});
 }
};
