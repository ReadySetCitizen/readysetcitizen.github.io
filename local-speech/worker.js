// Only static, integrity-checked resources enter this worker.
const base=new URL('./',location.href);
const request=self.fetch.bind(self);
let model, device, library;
async function load(){
 const response=await request(new URL('assets.json',base),{cache:'no-store'});
 if(!response.ok)throw Error('Missing manifest');
 const files=await response.json();
 const total=Object.values(files).reduce((n,[size])=>n+size,0);
 let loaded=0,cache;
 try{cache=await caches.open('rsc-whisper-base-en-v1')}catch{}
 const blobs=new Map();
 for(const [name,[size,hash]] of Object.entries(files)){
  const url=new URL(name,base);
  if(!url.href.startsWith(base.href))throw Error('Invalid asset');
  const key=url.href+'?sha256='+hash;
  let res;
  try{res=await cache?.match(key)}catch{}
  const cached=!!res;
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
 return output.text.trim();
}
self.onmessage=async ({data})=>{
 try{
  if(data.init){
   await load();
   if(data.gpu&&navigator.gpu){
    try{await init('webgpu')}catch{await init('wasm')}
   }else await init('wasm');
   postMessage({ready:device});return;
  }
  const audio=data.audio;
  if(!(audio instanceof Float32Array)||audio.length>256000)throw Error('Invalid input');
  let voiced=0;
  for(let i=0;i+320<=audio.length;i+=320){
   let power=0;
   for(let j=i;j<i+320;j++)power+=audio[j]**2;
   if(power/320>.004**2)voiced++;
  }
  if(voiced<6){postMessage({text:'',device});return}
  let text;
  try{text=await transcribe(audio)}catch(e){
   if(device!=='webgpu')throw e;
   await init('wasm');text=await transcribe(audio);
  }
  postMessage({text,device});
 }catch(error){
  postMessage({error:error.message});
 }
};
