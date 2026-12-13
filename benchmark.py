from pathlib import Path
from itertools import combinations
import pandas as pd

p=Path('ml-latest-small')
r=pd.read_csv(p/'ratings.csv')
users=sorted(r.userId.unique())
likes={u:set() for u in users}
positive=r[r.rating>=4]
for u,movie in zip(positive.userId,positive.movieId):
    likes[u].add(movie)
sim={}
for a,b in combinations(users,2):
    common=len(likes[a]&likes[b])
    union=len(likes[a])+len(likes[b])-common
    score=0
    if union:
        score=common/union
    sim[a,b]=(score,common)

def graph(ids,t=.1,min_common=0):
    ids=sorted(ids)
    g={u:set() for u in ids}
    for a,b in combinations(ids,2):
        score,n=sim[a,b]
        if score>=t and n>=min_common:
            g[a].add(b)
            g[b].add(a)
    return g

def valid(g,c):
    if len(set(c))!=len(c):
        return False
    for v in c:
        if v not in g:
            return False
    for a,b in combinations(c,2):
        if b not in g[a]:
            return False
    return True

def density(g):
    return sum(map(len,g.values()))/(len(g)*(len(g)-1)) if len(g)>1 else 0


import time
import random

class Deadline(Exception):
    pass

def check(end):
    if time.perf_counter()>=end:
        raise Deadline

def solve(g,name,seconds=2,bound=True,retain=0):
    start=time.perf_counter()
    end=start+seconds
    best=set()
    calls=0
    cut=0
    maximal=0
    kept=[]
    def update(c):
        nonlocal best
        if len(c)>len(best):
            best=set(c)
    def branch(c,p):
        nonlocal calls,cut
        check(end)
        calls+=1
        update(c)
        while p:
            check(end)
            if bound and len(c)+len(p)<=len(best):
                cut+=1
                return
            v=max(p,key=lambda x:(len(p&g[x]),-x))
            p.remove(v)
            branch(c|{v},p&g[v])
    def bron(c,p,x):
        nonlocal calls,maximal
        check(end)
        calls+=1
        update(c)
        if not p and not x:
            if c:
                maximal+=1
                if len(kept)<retain:
                    kept.append(c.copy())
            return
        u=max(p|x,key=lambda v:(len(p&g[v]),-v))
        for v in sorted(p-g[u]):
            bron(c|{v},p&g[v],x&g[v])
            p.remove(v)
            x.add(v)

    status='complete'
    try:
        if name=='brute':
            for k in range(1,len(g)+1):
                for c in combinations(g,k):
                    check(end)
                    calls+=1
                    if k>len(best) and valid(g,c):
                        update(c)
        elif name=='greedy':
            c=set()
            p=set(g)
            while p:
                check(end)
                v=max(p,key=lambda x:(len(p&g[x]),-x))
                c.add(v)
                update(c)
                p &= g[v]
        elif name=='branch':
            branch(set(),set(g))
        elif name=='bk':
            bron(set(),set(g),set())
        else:
            raise ValueError(name)
    except Deadline:
        status='timeout'
    dt=time.perf_counter()-start
    assert valid(g,best)
    return dict(algorithm=name,status=status,seconds=dt,clique_size=len(best),clique=best,
                certified=status=='complete' and name!='greedy',calls=calls,pruned=cut,
                maximal=maximal,retained=kept)

def run(g):
    rows=[]
    for a in ['brute','greedy','branch','bk']:
        if a=='brute' and len(g)>16:
            rows.append(dict(algorithm=a,status='skipped',clique_size=None,seconds=None,certified=False))
        else:
            x=solve(g,a)
            x.pop('clique')
            x.pop('retained')
            rows.append(x)
    exact={x['clique_size'] for x in rows if x['certified']}
    assert len(exact)<=1
    optimum=next(iter(exact),None)
    for row in rows:
        row['optimum']=optimum
        if optimum is not None and row['clique_size'] is not None:
            assert row['clique_size']<=optimum
        row['n']=len(g)
        row['density']=density(g)
    return rows

import matplotlib.pyplot as plt

rows=[]
for trial in range(3):
    order=users.copy()
    random.Random(101+trial).shuffle(order)
    for n in [12,20,40,80]:
        g=graph(order[:n])
        a=solve(g,'branch',bound=False)
        b=solve(g,'branch',bound=True)
        if a['certified'] and b['certified']:
            assert a['clique_size']==b['clique_size']
        for flag,x in [(False,a),(True,b)]:
            rows.append(dict(trial=trial,n=n,bound=flag,status=x['status'],calls=x['calls'],pruned=x['pruned']))
d=pd.DataFrame(rows)
d.to_csv('pruning.csv',index=False)
for flag,x in d[d.status=='complete'].groupby('bound'):
    q=x.groupby('n').calls.median()
    plt.plot(q.index,q.values,'o-',label=str(flag))
plt.yscale('log')
plt.xlabel('users')
plt.ylabel('recursive calls')
plt.legend(title='bound enabled')
plt.tight_layout()
plt.savefig('pruning.png')
plt.close()

# try this to look at differences in recursive calls on pairs that both finished
# finished=d[d.status=='complete']
# paired=finished.pivot(index=['trial','n'],columns='bound',values='calls')
# paired=paired.reindex(columns=[False,True]).dropna()
# print(paired[False]-paired[True])
