from pathlib import Path
import pandas as pd

p=Path('ml-latest-small')
r=pd.read_csv(p/'ratings.csv')

q=r[r.rating>=4]
print(len(q),len(q)/len(r))
u=sorted(r.userId.unique())
d={i:set() for i in u}
for i,j in zip(q.userId,q.movieId):
    d[i].add(j)

from itertools import combinations

s=[]
for a,b in combinations(u,2):
    common=len(d[a]&d[b])
    union=len(d[a]|d[b])
    score=0
    if union:
        score=common/union
    s.append((a,b,score,common))
print(s[:10])

# try this to compare jaccard with the overlap coefficient
# for a,b,score,common in s[:20]:
#     smaller=min(len(d[a]),len(d[b]))
#     if smaller:
#         print(a,b,score,common/smaller)
