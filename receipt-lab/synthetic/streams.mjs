export function* streams() {
  const markers={ok:['progress','checkpoint'],conflict:['receipt',['01','A','r','failed',31]],expired:['receipt',['02','B','r','ok',19]],mismatch:['receipt',['01','B','r','ok',31]]};
  for(const n of [8,16,32,64,128]) for(let position=0;position<n;position++) for(const [expected,marker] of Object.entries(markers)){
    const data=Array.from({length:n},(_,i)=>['progress',i]);
    data[position]=marker;
    data.push(['receipt',['01','A','r','ok',31]],['receipt',['02','B','r','ok',31]]);
    yield {n,position,expected,data};
  }
}
