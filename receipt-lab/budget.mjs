// Append exact duplicates of the last success, without altering the original corpus.
import assert from 'node:assert/strict';
import {streams} from './synthetic/streams.mjs';
import {readBack} from './history.mjs';
console.log('extra,cases,miss_tail,miss_kept,false_hold,tail_bytes,kept_bytes,delta');
for(let extra=0;extra<=5;extra++) {
  let cases=0, missed=0, lost=0, held=0, tailBytes=0, keptBytes=0;
  for(const {data,expected} of streams()) {
    const rows=data.concat(Array(extra).fill(data.at(-1)));
    const tail=readBack(rows.slice(-12),'full');
    const kept=readBack(rows,'receipts');
    assert.equal(readBack(rows,'full').code,expected);
    assert.equal(kept.code,expected);
    cases++;
    missed+=Number(expected!=='ok' && tail.code==='ok');
    lost+=Number(expected!=='ok' && kept.code==='ok');
    held+=Number(expected==='ok' && (tail.code!=='ok' || kept.code!=='ok'));
    tailBytes+=tail.bytes;
    keptBytes+=kept.bytes;
  }
  console.log([extra,cases,missed,lost,held,tailBytes,keptBytes,keptBytes-tailBytes].join(','));
}
