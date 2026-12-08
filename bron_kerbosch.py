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

g=graph(users[:150],.15)
cs=bk(g)
print(len(cs),max(map(len,cs),default=0))
assert all(valid(g,c) for c in cs)

# try this to compare the clique counts at a higher threshold
# for cutoff in [.15,.2,.3]:
#     small=graph(users[:100],cutoff)
#     groups=bk(small)
#     print(cutoff,len(groups),max(map(len,groups),default=0))
