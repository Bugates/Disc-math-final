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

for t in [.05,.1,.15,.2,.3,.4]:
    n=0
    for a,b,score,common in s:
        if score>t:
            n+=1
    print(t,n)

# using a strict cutoff here rather than including ties

# try this to check how exact ties affect the cutoff
# for cutoff in [.1,.4]:
#     strict=0
#     inclusive=0
#     for a,b,score,common in s:
#         if score>cutoff:
#             strict+=1
#         if score>=cutoff:
#             inclusive+=1
#     print(cutoff,strict,inclusive)
