import assert from 'node:assert/strict';
import { test } from 'node:test';
import { check, elapsed, report } from './src/receipt.mjs';
import { ticket, timeline } from './synthetic/cases.mjs';

test('same count and same IDs, swapped links', () => {
  const {jobs, receipts} = ticket('swap');
  assert.deepEqual(new Set(jobs.map(x=>x[1])),new Set(receipts.map(x=>x[1])));
  assert.equal(check(jobs,receipts).code,'mismatch');
  assert.equal(check(jobs,receipts).rows.length,2);
});
test('known, missing, conflicting, stale and same origin', () => {
  for (const [scenario, expected] of Object.entries({good:'ok',missing:'missing',conflict:'conflict',stale:'expired',echo:'echo',failed:'failed'})) {
    const {jobs,receipts}=ticket(scenario);
    assert.equal(check(jobs,receipts).code,expected);
  }
});
test('duplicate message and order do not change the result',()=>{
  const {jobs,receipts}=ticket('good');
  assert.deepEqual(check(jobs,[...receipts,...receipts].reverse()),check(jobs,receipts));
  assert.equal(check([...jobs,...jobs],receipts).code,'invalid');
  assert.equal(check([],[]).code,'invalid');
  assert.equal(check(jobs,[...receipts,['3','X','audit','ok',30]]).code,'mismatch');
});
test('identical totals do not determine the bottleneck',()=>{
  assert.deepEqual(elapsed(timeline('approval'),19),{total:19,tools:10,wait:6,overlap:0,unknown:3});
  assert.deepEqual(elapsed(timeline('gap'),19),{total:19,tools:10,wait:0,overlap:0,unknown:9});
});
test('concurrency, half-open intervals and clipping',()=>{
  assert.deepEqual(elapsed([['tool',2,10],['tool',4,14],['wait',9,20]],18),{total:18,tools:12,wait:9,overlap:5,unknown:2});
  assert.throws(()=>elapsed([['tool',4,1]],4));
  assert.throws(()=>elapsed([['other',0,1]],4));
  assert.throws(()=>elapsed([],NaN));
});
test('muting reports or disabling metrics leaves verification alone',()=>{
  const trace=timeline('approval');
  for(const scenario of ['good','missing','swap','echo','conflict','failed','stale']){
    const t=ticket(scenario);
    const all=report(t,trace,19,'all',true);
    const quiet=report(t,trace,19,'quiet',false);
    const brief=report(t,trace,19,'brief',false);
    assert.deepEqual(quiet.audit,all.audit);
    assert.deepEqual(brief.audit,all.audit);
    assert.equal(brief.messages.length,2);
    assert.equal(quiet.messages.length,0);
    assert.equal(quiet.time,null);
    assert.equal(report(t,trace,4,'quiet',false).state,'approval');
    assert.equal(report(t,trace,10,'quiet',false).state,'working');
    assert.equal(report(t,trace,19,'quiet',false).state,scenario==='good'?'matched':'review');
  }
});
