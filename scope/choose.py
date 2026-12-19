from itertools import combinations

def leaders(book, seen):
    hits={k:sum(v[i]==y for i,y in seen) for k,v in book.items()}
    return [k for k in book if hits[k]==max(hits.values())]

def winner(book, seen):
    return leaders(book,seen)[-1]

def select(book, ask):
    seen=[]
    left=list(range(len(next(iter(book.values())))))
    for _ in range(2):
        pairs=list(combinations(leaders(book,seen),2))
        i=max(left,key=lambda j:sum(book[a][j]!=book[b][j] for a,b in pairs))
        left.remove(i)
        seen.append((i,ask(i)))
    return winner(book,seen),seen

def scores(actual,previous,chosen):
    if not len(actual)==len(previous)==len(chosen):raise ValueError('unequal lengths')
    changes=[(a==p,a==c) for a,p,c in zip(actual,previous,chosen)]
    return sum(not c for p,c in changes),changes.count((False,True)),changes.count((True,False))
