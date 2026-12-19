from pathlib import Path
from hashlib import sha256
import json, sys
from cases import streams,root,base
from choose import select
from adapters import sources,measure

def encode(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
def digest(data):return sha256(data).hexdigest()
def collect(dest):
    dest.mkdir(exist_ok=False,parents=True)
    assert sources()==json.loads((root/'sources.json').read_bytes()),'Version mismatch; compare sources.json'
    policy={p.name:digest(p.read_bytes()) for p in sorted(root.iterdir()) if p.suffix=='.py' or p.name in ['sources.json','protocol.md','requirements.txt']}
    def lock(name,data):
        with (dest/name).open('xb') as f:f.write(encode(data))
        return digest((dest/name).read_bytes())
    link=lock('freeze.json',policy)
    records={}; trace=[]
    for family,(projects,p,t) in streams.items():
        book={'Default':[base(family,x) for x in p]}
        targets={'Default':[base(family,x) for x in t]}
        for j,k in enumerate(projects):
            observed={}
            def ask(i):
                assert len(observed)<2 and i not in observed
                observed[i]=measure(k,p[i]);return observed[i]
            if j:
                picked,seen=select(book,ask)
                previous=projects[j-1]
                decision={'project':k,'prev_hash':link,'chosen':picked,'seen':seen,'previous':previous,
                          'predictions':{q:targets[q] for q in ('Default',previous,picked)}}
                link=lock(k+'-predictions.json',decision)
                trace.append(decision)
            values=[measure(k,x) for x in t]
            probes=[observed[i] if i in observed else measure(k,x) for i,x in enumerate(p)]
            records[k]={'probe':probes,'test':values}
            link=lock(k+'-observed.json',{'prev_hash':link,'project':k,**records[k]})
            book[k]=probes;targets[k]=values
            print('locked',k,link[:12],flush=True)
    lock('data.json',{'freeze':policy,'trace':trace,'records':records,'last_hash':link})
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    collect(Path(sys.argv[1]))
