class TrialInput extends AudioWorkletProcessor {
 process(inputs){
  // Some stereo microphones deliver signal on only one channel.
  let best,energy=-1;
  for(const channel of inputs[0]||[]){
   let power=0;
   for(const sample of channel)power+=sample*sample;
   if(power>energy){energy=power;best=channel}
  }
  if(best)this.port.postMessage(best);
  return true;
 }
}
registerProcessor('trial-input',TrialInput);
