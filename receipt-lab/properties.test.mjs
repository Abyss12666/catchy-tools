import assert from 'node:assert/strict';
import {test} from 'node:test';
import {check,elapsed,report} from './src/receipt.mjs';
import {ticket,timeline} from './synthetic/cases.mjs';

test('an absent receipt stream is unknown, no inference about execution',()=>{
  const x=ticket('good'); x.receipts=null;
  assert.equal(report(x,timeline('approval'),19,'all',false).audit.code,'unknown');
  assert.equal(report(x,timeline('approval'),19,'quiet',false).state,'review');
});
test('same inputs under all six notification and timing combinations',()=>{
  for (const kind of ['good','swap','echo','conflict','stale','failed','missing']) {
    for (const fixture of ['gap','approval','parallel']) {
      const trace=timeline(fixture),x=ticket(kind);
      for(let now=0;now<=x.end;now++) {
        const ref=report(x,trace,now,'all',true);
        for(const mode of ['brief','quiet','all']) for(const metrics of [true,false]) {
          const r=report(x,trace,now,mode,metrics);
          assert.deepEqual(r.audit,ref.audit);
          assert.equal(r.state,ref.state);
          assert.deepEqual(r.time,metrics?ref.time:null);
          assert.ok(r.messages.every(m=>m[0]<=now));
          if(now<x.end) assert.equal(r.audit,null);
        }
      }
    }
  }
});
test('independent second-by-second timing oracle, 2000 traces',()=>{
  let seed=29099;
  const pick=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)%n;
  for(let k=0;k<2000;k++) {
    const end=pick(50), trace=Array.from({length:pick(12)},()=>{
      const a=pick(60); return [pick(2)?'tool':'wait',a,a+pick(20)];
    });
    const ref={total:end,tools:0,wait:0,overlap:0,unknown:0};
    for(let t=0;t<end;t++){
      const seen=new Set(trace.filter(([,a,b])=>a<=t && t<b).map(x=>x[0]));
      ref.tools+=Number(seen.has('tool')); ref.wait+=Number(seen.has('wait'));
      ref.overlap+=Number(seen.size===2); ref.unknown+=Number(!seen.size);
    }
    assert.deepEqual(elapsed(trace,end),ref);
  }
});
test('all 873 permutations up to six slots',()=>{
  function* perms(xs) {
    if(xs.length===0){yield [];return;}
    for(const x of xs) for(const rest of perms(xs.filter(y=>x!==y))) yield [x,...rest];
  }
  let mismatch=0;
  for(let n=1;n<=6;n++){
    const ids=Array.from({length:n},(_,i)=>'K'+i);
    const jobs=ids.map((x,i)=>['S'+i,x,'source']);
    for(const ordered of perms(ids)){
      const r=check(jobs,ordered.map((x,i)=>['S'+i,x,'other','ok',50]),19);
      const expected=jobs.filter((job,i)=>job[1]!==ordered[i]).map(job=>job[0]);
      assert.deepEqual(r.rows,expected);
      assert.equal(r.code,expected.length?'mismatch':'ok');
      if(expected.length) mismatch++;
    }
  }
  assert.equal(mismatch,867);
});
test('malformed records and ranges',()=>{
  const {jobs,receipts}=ticket('good');
  for(const row of [null,[],['','B','z','ok',25],['x','B','z','ok',-1],['x','B','z','pending',20]]){
    assert.equal(check(jobs,[...receipts,row],19).code,'invalid');
  }
  assert.equal(check([null],receipts,19).code,'invalid');
  assert.throws(()=>report(ticket('good'),[],22,'all',true));
  assert.throws(()=>ticket('unknown')); assert.throws(()=>timeline('unknown'));
});
test('whitespace around an identifier cannot manufacture independence',()=>{
  const {jobs,receipts}=ticket('echo');
  receipts[0][2]+=' ';
  assert.equal(check(jobs,receipts,19).code,'invalid');
});
test('turning off metrics preserves validation',()=>{
  for(const on of [false,true]){
    assert.throws(()=>report(ticket('good'),[['wait',-1,5]],3,'brief',on),RangeError);
    assert.throws(()=>report(ticket('good'),[['tool',1,24]],3,'all',on),RangeError);
  }
});
test('two truncated inputs agreeing cannot prove completeness',()=>{
  const {jobs,receipts}=ticket('good');
  assert.equal(check(jobs.slice(0,1),receipts.slice(0,1),19).code,'ok');
  assert.equal(check(jobs,receipts.slice(0,1),19).code,'missing');
});
