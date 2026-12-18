// Catchy Receipt Lab. The plan must come from an independent, complete roster.
import { readFileSync } from 'node:fs';
import { check } from './src/receipt.mjs';
const load = file => JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(readFileSync(file)), (key,value,context)=>{
  if (typeof value === 'number' && !/^(0|[1-9][0-9]*)$/.test(context?.source)) throw Error();
  return value;
});
try {
  const [plan, records, time] = process.argv.slice(2);
  if (process.argv.length !== 5 || !/^(0|[1-9][0-9]*)$/.test(time)) throw Error();
  const result = check(load(plan), load(records), Number(time));
  if (result.code === 'invalid') throw Error();
  console.log(JSON.stringify(result));
  process.exitCode = result.code === 'ok' ? 0 : 1;
} catch {
  console.error('Usage: node verify.mjs PLAN.json RECEIPTS.json TIME   (UTF-8 arrays and a nonnegative safe integer)');
  process.exitCode = 2;
}
