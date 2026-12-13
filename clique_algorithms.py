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

g=graph(users[:15])
print(bb(g))
assert len(bb(g)[0])==len(brute(g))

# try this to compare the call counts with pruning enabled and disabled
# small=graph(users[:12])
# clique1,calls1,skipped1=bb(small,bound=True)
# clique2,calls2,skipped2=bb(small,bound=False)
# print(len(clique1),len(clique2))
# print(calls1,calls2,skipped1)
