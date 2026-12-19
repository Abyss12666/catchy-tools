"""Replay the locked predictions and write or verify every table (stdlib only)."""
from itertools import combinations, permutations
from collections import Counter
import json,io,csv,sys
from cases import streams,root,base
from collect import digest, encode
from choose import select, winner, scores


def compute():
    data=json.loads((root/'data.json').read_bytes())
    for name,h in data['freeze'].items():
        assert digest((root/name).read_bytes())==h,name
    link=digest(encode(data['freeze']))
    trace=iter(data['trace']);result={};rows=[];pairs=[]
    for family,(ids,p,t) in streams.items():
        book={'Default':[base(family,x) for x in p]}
        tests={'Default':[base(family,x) for x in t]}
        report=[]
        for j,k in enumerate(ids):
            actual=data['records'][k]
            assert len(actual['test'])==24 and len(actual['probe'])==12
            if j:
                old=ids[j-1]
                picked,seen=select(book,actual['probe'].__getitem__)
                lock=next(trace)
                assert lock==dict(project=k,prev_hash=link,chosen=picked,seen=list(map(list,seen)),previous=old,
                                  predictions={q:tests[q] for q in ('Default',old,picked)})
                link=digest(encode(lock))
                y=actual['test']
                errors={q:scores(y,tests[old],v)[0] for q,v in tests.items()}
                n,fix,lost=scores(y,tests[old],tests[picked]);assert n==errors[old]-fix+lost
                trials=[]
                for a,b in combinations(range(len(p)),2):
                    win=winner(book,[(i,actual['probe'][i]) for i in (a,b)])
                    trials.append(errors[win]);pairs.append([family,k,a,b,win,errors[win]])
                assert len(trials)==66
                report.append(dict(id=k,previous=old,selected=picked,probes=[[p[i],z] for i,z in seen],
                                   default=errors['Default'],last=errors[old],active=n,first=trials[0],
                                   random_sum=sum(trials),fixed=fix,lost=lost,oracle=min(errors.values())))
                for i,x in enumerate(t):
                    before,after=tests[old][i],tests[picked][i]
                    rows.append([family,k,json.dumps(x),y[i],tests['Default'][i],old,before,picked,after,
                                 ('fixed' if y[i]==after else 'lost') if (before==y[i])!=(after==y[i]) else 'same correctness'])
            link=digest(encode(dict(prev_hash=link,project=k,**actual)))
            book[k]=actual['probe'];tests[k]=actual['test']
        counts=Counter()
        err={(a,b):sum(x!=y for x,y in zip(tests[a],tests[b])) for a in ids for b in tests}
        for order in permutations(ids):
            delta=0
            for j,k in enumerate(order[1:],1):
                avail={q:book[q] for q in ('Default',*order[:j])}
                pick,_=select(avail,book[k].__getitem__)
                delta+=err[k,order[j-1]]-err[k,pick]
            counts['better' if delta>0 else 'worse' if delta<0 else 'tied']+=1
        totals={q:sum(r[q] for r in report) for q in ('default','last','active','first','random_sum','fixed','lost','oracle')}
        totals['test_count']=len(t)*len(report)
        result[family]=dict(seed=ids[0],rounds=report,totals=totals,permutations=dict(counts))
    assert link==data['last_hash'] and next(trace,None) is None
    result['expand']=all(v['totals']['active']<min(v['totals']['default'],v['totals']['last'],v['totals']['random_sum']/66)
                         and v['rounds'][-1]['active']<=v['rounds'][-1]['last'] for v in result.values())
    def table(header,body):
        text=io.StringIO();writer=csv.writer(text,lineterminator='\n');writer.writerow(header.split());writer.writerows(body);return text.getvalue().encode()
    return {'summary.json':encode(result),'scores.csv':table('family project input_json actual default last_rule last_prediction selected_rule selected_prediction change',rows),
            'pairs.csv':table('family project probe_index_a probe_index_b selected errors',pairs)}

if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    for name,raw in compute().items():
        if sys.argv[1:]==['--write']:(root/name).write_bytes(raw)
        assert (root/name).read_bytes()==raw,name
        print('OK',name,digest(raw)[:12])
