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

from collections import Counter
import matplotlib.pyplot as plt

g=graph(users,.15)
a=solve(g,'bk',seconds=10,retain=20000)
cs=[c for c in a['retained'] if len(c)>1]
print(a['status'],a['maximal'],len(a['retained']))
print('complete retention',a['certified'] and a['maximal']==len(a['retained']))
c=Counter(u for group in cs for u in group)
print(c.most_common(10))
plt.hist(list(c.values()),bins=25)
plt.xlabel('clique memberships')
plt.ylabel('users')
plt.tight_layout()
plt.savefig('overlapping_memberships.png')
plt.close()

# another way to see overlap is to plot the two clique sizes
pairs=[(len(x),len(y),len(x&y)) for x,y in combinations(cs[:100],2) if x&y]
if pairs:
    plt.scatter([x for x,y,z in pairs],[y for x,y,z in pairs],c=[z for x,y,z in pairs],alpha=.4)
    plt.colorbar(label='shared users')
    plt.xlabel('size of first clique')
    plt.ylabel('size of second clique')
    plt.tight_layout()
    plt.savefig('clique_pair_overlap.png')
    plt.close()

# try this to visualize clique sizes rather than memberships
# sizes=Counter(len(group) for group in cs)
# if sizes:
#     plt.bar(list(sizes),list(sizes.values()))
#     plt.xlabel('clique size')
#     plt.ylabel('retained cliques')
#     plt.savefig('retained_clique_sizes.png')
#     plt.close()
