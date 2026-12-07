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


def density(g):
    return sum(map(len,g.values()))/(len(g)*(len(g)-1)) if len(g)>1 else 0

def edges(g):
    return sum(map(len,g.values()))//2

g=graph(users)
print(len(g),edges(g),density(g))
print(list(g.items())[:2])
# try requiring more than just a good ratio
g2=graph(users,min_common=3)
print(edges(g2))

# try this to see how a minimum number of shared movies changes the graph
# for minimum in [0,1,3,5]:
#     sample=graph(users[:100],.1,min_common=minimum)
#     print(minimum,edges(sample),density(sample))
