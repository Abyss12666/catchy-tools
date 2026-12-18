import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {check, elapsed} from './src/receipt.mjs';
import {spawnSync} from 'node:child_process';

test('labels with hidden characters are invalid',()=>{
  for(const suffix of ['\u200b','\0','\ud800','\ufe0f','\u00ad','e\u0301']){
    assert.equal(check([['a','1','r']],[['a','1','r'+suffix,'ok',20]]).code,'invalid');
  }
});
test('one reason per affected row',()=>{
  const audit=check([['a','1','r'],['b','2','s']],[['a','1','q','failed',20]]);
  assert.deepEqual(audit.issues,[['a',['failed']],['b',['missing']]]);
});
test('large safe counters retain the exact overlap',()=>{
  const end=Number.MAX_SAFE_INTEGER;
  assert.equal(elapsed([['tool',0,end],['wait',0,2]],end).overlap,2);
});
test('the CLI rejects input rounded to an integer',()=>{
  function invoke(sample) {
    return spawnSync(process.execPath,['verify.mjs','synthetic/plan.json',`synthetic/${sample}.json`,'19'],
                     {cwd:new URL('.',import.meta.url), encoding:'utf8', timeout:10000});
  }
  for (const [sample, status, code] of [['returned',0,'ok'],['swap',1,'mismatch']]) {
    const result = invoke(sample);
    assert.equal(result.status,status);
    assert.equal(JSON.parse(result.stdout).code,code);
  }
  const example = new URL('synthetic/fraction.json',import.meta.url);
  const raw = readFileSync(example,'utf8');
  assert.match(raw,/19\.99999999999999999/);
  assert.deepEqual(JSON.parse(raw),JSON.parse(readFileSync(new URL('synthetic/returned.json',import.meta.url),'utf8')));
  assert.equal(invoke('fraction').status,2);
});
