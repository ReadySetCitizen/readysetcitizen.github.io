// The recognizer receives PCM only. No expected answer or grading context.
export function localEngine(report){
 let worker,pending,device;
 function dispose(){
  worker?.terminate();worker=null;
  pending?.reject(Error('Local recognition stopped.'));pending=null;
 }
 function send(data,timeout){
  return new Promise((resolve,reject)=>{
   const timer=setTimeout(()=>{dispose()},timeout);
   pending={resolve:r=>{clearTimeout(timer);pending=null;resolve(r)},
            reject:e=>{clearTimeout(timer);pending=null;reject(e)}};
   worker.postMessage(data,data.audio?[data.audio.buffer]:[]);
  });
 }
 async function load(gpu){
  worker=new Worker(new URL('./worker.js',import.meta.url),{type:'module'});
  worker.onmessage=({data})=>{
   if(data.progress!==undefined)report(data.progress);
   else if(data.error)pending?.reject(Error('Model check or processing failed. Reload to retry with CPU.'));
   else pending?.resolve(data);
  };
  worker.onerror=()=>dispose();
  device=(await send({init:true,gpu},240000)).ready;
  return device;
 }
 class LocalRecognition {
  chunks=[];
  release(){
   this.stream?.getTracks().forEach(track=>track.stop());
   this.node?.disconnect();
   if(this.node)this.node.port.onmessage=null;
   if(this.ctx&&this.ctx.state!=='closed')this.ctx.close().catch(()=>{});
  }
  abort(){
   this.aborted=true;this.release();this.chunks=[];
  }
  async start(){
   try{
    if(!worker||pending)throw Error('Local model unavailable. Reload the check.');
    this.ctx=new AudioContext({sampleRate:16000});
    await this.ctx.resume();
    if(this.aborted)return;
    await this.ctx.audioWorklet.addModule(new URL('./capture.js',import.meta.url));
    if(this.aborted)return;
    this.stream=await navigator.mediaDevices.getUserMedia({audio:{
     channelCount:1,echoCancellation:true,noiseSuppression:true,autoGainControl:true
    }});
    if(this.aborted){this.release();return}
    if(this.ctx.sampleRate!==16000)throw Error('Unsupported sample rate');
    this.node=new AudioWorkletNode(this.ctx,'trial-input');
    this.node.port.onmessage=({data})=>{if(this.chunks.length<2000)this.chunks.push(data)};
    this.ctx.createMediaStreamSource(this.stream).connect(this.node);
    this.node.connect(this.ctx.destination);
    this.onstart();
   }catch(e){
    this.release();
    if(!this.aborted)this.onerror({error:e.name==='NotAllowedError'?'not-allowed':'audio-capture'});
   }
  }
  async stop(){
   this.release();
   if(!this.node){this.abort();this.onerror({error:'audio-capture'});return}
   const audio=new Float32Array(this.chunks.reduce((n,c)=>n+c.length,0));
   let offset=0;
   for(const chunk of this.chunks){audio.set(chunk,offset);offset+=chunk.length}
   this.chunks=[];
   const started=performance.now();
   try{
    const response=await send({audio},45000);
    if(this.aborted)return;
    this.elapsed=performance.now()-started;this.device=response.device;
    const row=[{transcript:response.text}];row.isFinal=true;
    this.onresult({results:[row]});this.onend();
   }catch{if(!this.aborted)this.onerror({error:'processing'})}
  }
 }
 return {load,dispose,LocalRecognition};
}
