// The recognizer receives PCM only. No expected answer or grading context.
export function localEngine(report,moon=false,cacheOnly=false){
 let worker,pending,device,closed=false;
 async function verifyGPU(){
  report('Testing WebGPU with a sample question…');
  const response=await fetch(new URL('../audio/jenny/preview.mp3',import.meta.url),{redirect:'error',signal:AbortSignal.timeout(10000)});
  if(!response.ok)throw Error('Missing sample');
  const context=new OfflineAudioContext(1,16000,16000);
  const audio=(await context.decodeAudioData(await response.arrayBuffer())).getChannelData(0).slice();
  if(closed)throw Error('Closed');
  const result=await send({audio},30000);
  if(result.device!=='webgpu'||!/^hello let (us|s) begin your citizenship practice what is the supreme law of the land$/.test(
    result.text.toLowerCase().replace(/[^a-z]+/g,' ').trim()))throw Error('GPU validation failed');
 }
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
 async function boot(gpu){
  worker=new Worker(new URL(moon?'./worker.js?v=8&engine=moonshine':'./worker.js?v=5',import.meta.url),{type:'module'});
  worker.onmessage=({data})=>{
   if(data.progress!==undefined)report(data.progress);
   else if(data.error)pending?.reject(Error('Model check or processing failed. Reload to retry with CPU.'));
   else pending?.resolve(data);
  };
  worker.onerror=()=>dispose();
  device=(await send({init:true,gpu,cacheOnly},240000)).ready;
  return device;
 }
 async function load(gpu){
  await boot(gpu);
  if(device==='webgpu'){
   try{await verifyGPU()}catch{
    dispose();
    if(closed)throw Error('Closed');
    report('GPU check failed. Switching to CPU…');
    await boot(false);
   }
  }
  return device;
 }
 // One worker accepts one inference at a time, including after cancellation.
 let queue=Promise.resolve();
 class LocalRecognition {
  chunks=[];
  release(){
   clearTimeout(this.watch);this.source?.disconnect();
   this.stream?.getTracks().forEach(track=>track.stop());
   this.node?.disconnect();
   if(this.node)this.node.port.onmessage=null;
   if(this.ctx&&this.ctx.state!=='closed')this.ctx.close().catch(()=>{});
  }
  abort(){
   this.aborted=true;this.invalidate();this.release();this.chunks=[];
  }
  async start(){
   try{
    if(!worker){this.onerror({error:'processing'});return}
    // Capture at the device rate. Preview a snapshot while the mic stays live.
    this.ctx=new AudioContext();
    await this.ctx.resume();
    if(this.aborted)return;
    await this.ctx.audioWorklet.addModule(new URL('./capture.js?v=3',import.meta.url));
    if(this.aborted)return;
    this.stream=await navigator.mediaDevices.getUserMedia(this.constraints);
    if(this.aborted){this.release();return}
    const track=this.stream.getAudioTracks()[0];
    track.addEventListener('ended',()=>{
     if(!this.aborted&&!this.stopped)this.onerror({error:'disconnected'});
    });
    this.label=track.label||'Microphone';
    this.node=new AudioWorkletNode(this.ctx,'trial-input');
    const rate=this.ctx.sampleRate;
    let length=0,peak=0,last=0,power=0;
    this.node.port.onmessage=({data})=>{
     if(this.aborted||this.stopped||length>=rate*15)return;
     this.chunks.push(data);length+=data.length;
     for(const sample of data){peak=Math.max(peak,Math.abs(sample));power+=sample*sample}
     if(!this.ready&&length>=rate*.10){
      this.ready=true;clearTimeout(this.watch);this.onstart();
     }
     if(length-last>=rate*.06){
      this.onlevel(peak,Math.sqrt(power/(length-last)));last=length;peak=0;power=0;
     }
    };
    this.watch=setTimeout(()=>this.onerror({error:'no-frames'}),3500);
    this.node.onprocessorerror=()=>this.onerror({error:'no-frames'});
    this.source=this.ctx.createMediaStreamSource(this.stream);
    this.source.connect(this.node);
    this.node.connect(this.ctx.destination);
   }catch(e){
    this.release();
    if(!this.aborted)this.onerror({error:e.name==='NotAllowedError'?'not-allowed':'audio-capture'});
   }
  }
  invalidate(){this.snapshot=null}
  preview(){
   if(this.snapshot||this.aborted||this.stopped||!this.ready)return;
   const task=this.snapshot=this.decode();
   task.then(result=>{
    if(this.snapshot!==task||this.stopped||this.aborted)return;
    if(result?.text)this.onpreview?.(result.text);
   },()=>{if(this.snapshot===task)this.invalidate()});
  }
  async decode(){
   const native=new Float32Array(this.chunks.reduce((n,c)=>n+c.length,0));
   let offset=0;
   for(const chunk of this.chunks){native.set(chunk,offset);offset+=chunk.length}

    const rate=this.ctx.sampleRate;
    const context=new OfflineAudioContext(1,Math.ceil(native.length*16000/rate),16000);
    const source=context.createBufferSource();
    source.buffer=context.createBuffer(1,native.length,rate);
    source.buffer.copyToChannel(native,0);
    source.connect(context.destination);source.start();
    const audio=(await context.startRendering()).getChannelData(0).slice();
    if(this.aborted)return;
    const task=queue.then(()=>{
     if(this.aborted)return;
     if(!worker)throw Error('Worker unavailable');
     return send({audio},45000);
    });
    queue=task.catch(()=>{});
    return task;
  }
  async stop(){
   this.stopped=true;
   this.release();
   if(!this.ready){this.onerror({error:'no-frames'});return}
   const started=performance.now();
   try{
    // A pause preview is reusable only if no new speech arrived.
    const task=this.snapshot;
    let response=await (task||this.decode());
    if(this.aborted)return;
    if(task&&!response?.text)response=await this.decode();
    this.chunks=[];
    if(this.aborted)return;
    if(response.captureError){this.onerror({error:response.captureError});return}
    this.elapsed=performance.now()-started;this.device=response.device;this.reason=response.reason;this.reviewOnly=response.reviewOnly;
    const row=[{transcript:response.text}];row.isFinal=true;
    this.onresult({results:[row]});this.onend();
   }catch{if(!this.aborted)this.onerror({error:'processing'})}
  }
 }
 return {load,dispose:()=>{closed=true;dispose()},LocalRecognition};
}
