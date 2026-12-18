// Sweep all possible tail lengths on exactly the same generated streams.
import {streams} from './synthetic/streams.mjs';
import {readBack} from './history.mjs';
import assert from 'node:assert/strict';
const corpus = [...streams()];
console.log('n,window,abnormal,missed,false_hold,bytes');
for (const n of [8,16,32,64,128]) {
  const batch = corpus.filter(r => r.n === n);
  for (let k=2; k<=130; ++k) {
    let missed = 0, held = 0, bytes = 0;
    for (const {expected, data, position} of batch) {
      const result = readBack(data.slice(-k), 'full');
      assert.equal(result.code, position < n+2-k ? 'ok' : expected);
      missed += Number(expected !== 'ok' && result.code === 'ok');
      held += Number(expected === 'ok' && result.code !== 'ok');
      bytes += result.bytes;
    }
    console.log([n,k,3*n,missed,held,bytes].join(','));
  }
}
