import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {streams} from './synthetic/streams.mjs';
import {readBack} from './history.mjs';
const corpus=[...streams()];
assert.equal(new Set(corpus.map(x=>JSON.stringify(x.data))).size,992);
const policies=['full','tail','receipts'];
function run(policy) {
  const start=performance.now();
  const values=corpus.map(x=>readBack(x.data,policy));
  const ms=performance.now()-start;
  return {ms,bytes:values.reduce((n,v)=>n+v.bytes,0),codes:values.map(v=>v.code)};
}
const stats=policies.map(policy=>({policy,...run(policy),times:[]}));
for(let i=0;i<12;i++) for(let j=0;j<3;j++) {
  const row=stats[(i+j)%3],trial=run(row.policy);
  assert.deepEqual(row.codes,trial.codes); assert.equal(row.bytes,trial.bytes); row.times.push(trial.ms);
}
const matrix=corpus.map(({n,position,expected},i)=>({n,position,expected,...Object.fromEntries(stats.map(r=>[r.policy,r.codes[i]]))}));
for(const r of stats){
  delete r.ms;delete r.codes;
  const sorted=[...r.times].sort((a,b)=>a-b);
  r.medianMs=(sorted[5]+sorted[6])/2;
  r.badPass=matrix.filter(m=>m.expected!=='ok'&&m[r.policy]==='ok').length;
  r.badHold=matrix.filter(m=>m.expected==='ok'&&m[r.policy]!=='ok').length;
  r.exact=matrix.filter(m=>m.expected===m[r.policy]).length;
}
assert(matrix.every(m=>m.expected===m.full && m.expected===m.receipts));
assert(matrix.every(m=>m.tail===(m.position<m.n-6?'ok':m.expected)));
console.log(JSON.stringify({cases:corpus.length,stats,matrix:process.argv.includes('--all')?matrix:undefined},null,2));
