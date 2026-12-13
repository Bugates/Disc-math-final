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


def bk(g):
    out=[]
    def rec(r,p,x):
        if not p and not x:
            if r:
                out.append(r)
            return
        u=max(p|x,key=lambda v:(len(g[v]&p),-v))
        for v in sorted(p-g[u]):
            rec(r|{v},p&g[v],x&g[v])
            p.remove(v)
            x.add(v)
    rec(set(),set(g),set())
    return out

def greedy(g):
    c=set()
    p=set(g)
    while p:
        v=max(p,key=lambda u:(len(g[u]&p),-u))
        c.add(v)
        p &= g[v]
    return c

def brute(g):
    best=set()
    for k in range(1,len(g)+1):
        for c in combinations(g,k):
            if len(c)>len(best) and valid(g,c):
                best=set(c)
    return best

def bb(g,bound=True):
    best=set()
    calls=0
    pruned=0
    def go(c,p):
        nonlocal best,calls,pruned
        calls+=1
        if len(c)>len(best):
            best=c
        while p:
            if bound and len(c)+len(p)<=len(best):
                pruned+=1
                return
            v=max(p,key=lambda x:(len(p&g[x]),-x))
            p.remove(v)
            go(c|{v},p&g[v])
    go(set(),set(g))
    return best,calls,pruned

def bkmax(g):
    return max(bk(g),key=len,default=set())

def branch(g):
    return bb(g)[0]

methods={'brute':brute,'greedy':greedy,'branch':branch,'bk':bkmax}

import time
import random

def measure(g):
    rows=[]
    for key,f in methods.items():
        if key=='brute' and len(g)>16:
            continue
        a=time.perf_counter()
        c=f(g)
        dt=time.perf_counter()-a
        assert valid(g,c)
        rows.append(dict(algorithm=key,n=len(g),seconds=dt,clique_size=len(c)))
    return rows

order=users.copy()
random.Random(101).shuffle(order)
rows=[]
for n in [8,12,16,40,80,160]:
    rows+=measure(graph(order[:n]))
print(pd.DataFrame(rows).to_string(index=False))

# try this to measure a tiny sample multiple times to see timing noise
# small=graph(order[:12])
# for trial in range(3):
#     print(trial,pd.DataFrame(measure(small)))
