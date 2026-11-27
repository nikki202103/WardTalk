const assert=require('node:assert/strict');
const {createDetector,remaining}=require('../static/voice.js');
function feed(d,from,to,level){let out;for(let t=from;t<=to;t+=40)out=d.sample(typeof level==='function'?level(t):level,t);return out;}
function start(floor=.002,speech=.08,sensitivity='normal'){
 const d=createDetector(sensitivity);feed(d,0,800,floor);assert(!d.started);feed(d,840,1440,speech);assert(d.started);return d;
}
let d=createDetector();feed(d,0,800,.002);feed(d,840,1200,t=>t===920?.2:.002);assert(!d.started);
d=start();assert(!feed(d,1480,2480,.001).complete);assert(feed(d,2520,3120,.001).complete);
// Regression: noise hovering around the old 0.45% threshold, including isolated spikes.
d=start(.0024);let completedAt=null;for(let t=1480;t<=3800;t+=40){const x=d.sample(t%240===40?.013:t%80===0?.0044:.0048,t);if(x.complete&&completedAt===null)completedAt=t;}assert(completedAt!==null&&completedAt<=3240,`noise blocked turn: ${completedAt}`);
// A sustained return to speech must restart the clock.
d=start();assert(!feed(d,1480,2280,.001).complete);assert(!feed(d,2320,2920,.08).complete);assert(!feed(d,2960,3960,.001).complete);assert(feed(d,4000,4600,.001).complete);
d=start(.0008,.004,'quiet');assert(feed(d,1480,3200,.0008).complete);
d=start(.025,.09);assert(feed(d,1480,3200,.025).complete);
assert.equal(remaining(300000,0),300);assert.equal(remaining(300000,299999),1);assert.equal(remaining(300000,300000),0);assert.equal(remaining(300000,500000),0);
console.log('PASS: onset, silence, noise near old threshold, transient spikes, resumed speech, quiet voice, steady background noise, timer.');
