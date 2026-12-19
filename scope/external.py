"""Re-evaluate locked choices on extra test inputs from six upstream projects."""
import json, re, math, sys, urllib.request, hashlib
from pathlib import Path
from cases import root,streams,base
from adapters import measure

def requirements(name,source):
    lines=source.splitlines()
    if name=='Node':
        assert 'i <= 1000' in source and 'i >= -1000' in source and 'Math.floor(x + 0.5)' in source
        for i in [*range(1001),*range(-5,-1001,-1)]:
            x=-0.500000000000001 if i==-5 else i/10.0
            yield x,math.floor(x+0.5)
    elif name=='Pillow':
        for x,y in re.findall(r'\((-?[\d.]+), (-?\d+)\)', '\n'.join(lines[99:109])):yield float(x),int(y)
    else:
        patterns={'Django':(26,39,r'f.clean\("([^"]*)"\), (True|False)'),
                  'Marshmallow':(327,353,r'field.deserialize\("([^"]*)"\) is (True|False)'),
                  'Git':(984,991,r'bool\.(true|false)\d (\S+) &&'),
                  'Click':(598,638,r'\("SHOUT", "([^"]*)", (True|False)\)')}
        a,b,pat=patterns[name]
        for x,y in re.findall(pat,'\n'.join(lines[a-1:b])):
            if name=='Git':x,y=y.strip('"'),x
            yield x,('on' if y.lower()=='true' else 'off')

def run():
    d=json.loads((root/'data.json').read_bytes());meta=json.loads((root/'provenance.json').read_bytes())['upstream_source_snapshots']
    out={}
    for entry in d['trace']:
        k=entry['project']
        if k not in ('Node','Git','Marshmallow','Pillow','Django','Click'):continue
        info=meta[k];src=(Path(sys.argv[1])/(k+'.source')).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(info['raw_snapshot'],timeout=25).read()
        assert hashlib.sha256(src).hexdigest()==info['sha256']
        family='integer' if k in ('Node','Pillow') else 'flag'
        _,probe,test=streams[family];seen=set(probe+test);cases=list(requirements(k,src.decode()))
        assert cases and len(cases)==len(dict(cases)),k
        rows=[]
        for x,y in cases:
            if x in seen:continue
            def apply(q):return base(family,x) if q=='Default' else measure(q,x)
            a=apply(entry['previous']);b=a if entry['chosen']==entry['previous'] else apply(entry['chosen'])
            rows.append([x,y,a,b])
        out[k]=dict(extracted=len(cases),new=len(rows),last=sum(y!=a for x,y,a,b in rows),active=sum(y!=b for x,y,a,b in rows),rows=rows)
        print(k,len(cases),len(rows),out[k]['last'],out[k]['active'],flush=True)
    assert out==json.loads((root/'upstream.json').read_bytes())
if __name__=='__main__':run()
