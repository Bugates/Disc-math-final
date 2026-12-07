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

import matplotlib.pyplot as plt

plt.hist([z for a,b,z,k in s],bins=50)
plt.xlabel('jaccard similarity')
plt.ylabel('pairs')
plt.tight_layout()
plt.savefig('similarity_histogram.png')
plt.close()

ts=[.05,.1,.15,.2,.3,.4]
plt.plot(ts,[sum(z>t for a,b,z,k in s) for t in ts],'o-')
plt.xlabel('cutoff')
plt.ylabel('edges')
plt.tight_layout()
plt.savefig('edge_counts.png')
plt.close()

# compare the jaccard score against raw overlap
plt.scatter([k for a,b,z,k in s],[z for a,b,z,k in s],s=2,alpha=.15)
plt.xlabel('shared liked movies')
plt.ylabel('jaccard')
plt.tight_layout()
plt.savefig('overlap_vs_jaccard.png')
plt.close()

# try this to look at the nonzero scores separately
# positive_scores=[score for a,b,score,common in s if score>0]
# plt.hist(positive_scores,bins=35)
# plt.xlabel('nonzero jaccard')
# plt.ylabel('pairs')
# plt.tight_layout()
# plt.savefig('nonzero_similarity.png')
# plt.close()
