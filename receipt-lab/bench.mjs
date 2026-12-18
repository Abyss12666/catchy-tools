import { strict as assert } from 'node:assert';
import { performance } from 'node:perf_hooks';
import {report} from './src/receipt.mjs';
import {ticket,timeline} from './synthetic/cases.mjs';

const config=[['all',true],['brief',true],['quiet',true],['quiet',false]];
const jobs=['good','missing','failed','conflict','echo','stale','swap'].map(ticket);
const trace=timeline('approval');
const tally=config.map(([mode,metrics])=>{
  const r=report(jobs[0],trace,19,mode,metrics);
  return {mode,metrics,messages:r.messages.length,bytes:Buffer.byteLength(JSON.stringify(r)),ms:[]};
});
function sample(index) {
  const [mode,metrics]=config[index];
  const before=performance.now();
  let matched=0,review=0,size=0;
  for(let i=0;i<7000;i++){
    const r=report(jobs[i%jobs.length],trace,19,mode,metrics);
    if(r.audit.code==='ok') matched++; else review++;
    size+=Buffer.byteLength(JSON.stringify(r));
  }
  const ms=performance.now()-before;
  assert.deepEqual([matched,review],[1000,6000]);
  return [ms,size];
}
for(const i of [0,1,2,3])sample(i);
for(let j=0;j<12;j++)for(let k=0;k<4;k++){
  const idx=(j+k)%4;
  const [ms,size]=sample(idx);
  tally[idx].ms.push(ms);
  tally[idx].batchBytes=size;
}
for(const x of tally){const a=[...x.ms].sort((a,b)=>a-b); x.medianMs=(a[5]+a[6])/2;}
console.log(JSON.stringify({callsPerRound:7000,rounds:12,tally},null,2));
