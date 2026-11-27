/* WardTalk 5.2: noise-tolerant audio-energy detector, not a speech classifier. */
(function(root){
'use strict';
const SILENCE_MS=1500;
function createDetector(sensitivity='normal'){
  const gain=({quiet:.65,normal:1,noisy:1.5})[sensitivity]||1;
  let floor=.002, onset=null, lastVoice=null, started=false, initial=[], first=null;
  let recent=[], aboveSince=null;
  return {
    sample(rms, now){
      rms=Math.max(0,Number(rms)||0);
      if(first===null)first=now;
      if(now-first<400){initial.push(rms);return {started:false,loud:false,calibrating:true,threshold:null,complete:false,quietMs:0};}
      if(initial.length){initial.sort((a,b)=>a-b);floor=Math.max(.0005,initial[Math.floor((initial.length-1)*.5)]);initial=[];}
      // Use a short median window to avoid one or two noisy audio frames.
      recent.push(rms);if(recent.length>5)recent.shift();
      const sorted=recent.slice().sort((a,b)=>a-b), smooth=sorted[Math.floor(sorted.length/2)];
      const onsetThreshold=Math.max(.004*gain,floor*(1+1.3*gain)+.001*gain);
      const releaseThreshold=Math.max(.0035*gain,floor*(1+1.0*gain)+.0015*gain);
      const threshold=started?Math.min(onsetThreshold,releaseThreshold):onsetThreshold;
      const loud=smooth>=threshold;
      if(!started){
        if(loud){if(onset===null)onset=now;if(now-onset>=120){started=true;lastVoice=now;aboveSince=now-120;}}
        else{onset=null;floor=.97*floor+.03*smooth;}
      }else if(loud){
        if(aboveSince===null)aboveSince=now;
        // A brief transient does not reset the pause clock. Sustained sound does.
        if(now-aboveSince>=120)lastVoice=now;
      }else aboveSince=null;
      const quietMs=started?Math.max(0,now-lastVoice):0;
      return {started,loud,calibrating:false,threshold,quietMs,complete:started&&!loud&&quietMs>=SILENCE_MS};
    },
    get started(){return started;}
  };
}
function remaining(deadline,now){return Math.max(0,Math.min(300,Math.ceil((deadline-now)/1000)));}
const api={createDetector,remaining,SILENCE_MS};
if(typeof module==='object'&&module.exports)module.exports=api;else root.WardVoice=api;
})(typeof globalThis!=='undefined'?globalThis:this);
