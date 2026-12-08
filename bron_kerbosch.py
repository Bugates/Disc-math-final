from pathlib import Path
from itertools import combinations
import pandas as pd

p=Path('ml-latest-small')
r=pd.read_csv(p/'ratings.csv')
m=pd.read_csv(p/'movies.csv')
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

def recommendations(c):
    if len(c)<2:
        return pd.DataFrame()
    target=min(c,key=lambda u:(len(likes[u]),u))
    seen=set(r[r.userId==target].movieId)
    peers=set(c)-{target}
    q=r[r.userId.isin(peers)&(r.rating>=4)&~r.movieId.isin(seen)]
    a=q.groupby('movieId').agg(peer_likes=('userId','nunique'),average=('rating','mean')).reset_index()
    a['fraction']=a.peer_likes/len(peers)
    a=a.merge(m[['movieId','title']],on='movieId')
    return a.sort_values(['fraction','average','movieId'],ascending=[False,False,True])

g=graph(users,.15)
cs=bk(g)
top=max(cs,key=len,default=set())
print('clique',sorted(top))
print(recommendations(top).head(10))

# try this to compare recommendations from the largest few groups
# groups=sorted(cs,key=len,reverse=True)
# for group in groups[:3]:
#     print(sorted(group))
#     print(recommendations(group).head(3))
