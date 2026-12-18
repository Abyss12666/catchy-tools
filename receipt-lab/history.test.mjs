import test from 'node:test';
import assert from 'node:assert/strict';
import {readBack} from './history.mjs';
const rows=[['receipt',['01','A','r','failed',31]],...Array.from({length:9},(_,i)=>['progress',i]),['receipt',['01','A','r','ok',31]],['receipt',['02','B','r','ok',31]]];
test('keep earlier receipt when later success conflicts',()=>{
  assert.equal(readBack(rows,'full').code,'conflict');
  assert.equal(readBack(rows,'tail').code,'ok');
  assert.equal(readBack(rows,'receipts').code,'conflict');
});
test('a missing upstream row cannot be recovered even with full history',()=>{
  assert.equal(readBack(rows.slice(1),'full').code,'ok');
  assert.equal(readBack(rows.slice(1),'receipts').code,'ok');
  assert.equal(readBack([['unidentified',rows[0][1]],...rows.slice(1)],'receipts').code,'unknown');
  assert.equal(readBack([['progress',rows[0][1]],...rows.slice(1)],'receipts').code,'ok');
});
