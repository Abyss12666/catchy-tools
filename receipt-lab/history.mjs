import {check} from './src/receipt.mjs';
function keep(stream,policy) {
  if(policy==='full') return stream;
  if(policy==='tail') return stream.slice(-8);
  if(policy!=='receipts') throw Error('unsupported policy');
  let progress=0;
  const saved=[];
  for(let i=stream.length-1;i>=0;i--) {
    if(stream[i][0]!=='progress'||progress++<8) saved.push(stream[i]);
  }
  return saved.reverse();
}
export function readBack(stream,policy) {
  const payload = JSON.stringify(keep(stream,policy));
  const decoded = JSON.parse(payload);
  if(decoded.some(x=>!['receipt','progress'].includes(x[0]))) return {code:'unknown',bytes:Buffer.byteLength(payload)};
  const original = decoded.filter(x=>x[0]==='receipt').map(x=>x[1]);
  return {code:check([['01','A','p'],['02','B','q']],original,19).code, bytes:Buffer.byteLength(payload)};
}
