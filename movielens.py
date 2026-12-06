from pathlib import Path
import pandas as pd

p=Path('ml-latest-small')
r=pd.read_csv(p/'ratings.csv')
m=pd.read_csv(p/'movies.csv')
print(r.head())
print('ratings',len(r))
print('users',r.userId.nunique())
print('movies',len(m))

import matplotlib.pyplot as plt

# see how the ratings are distributed
counts=r.rating.value_counts().sort_index()
print(counts)
counts.plot(kind='bar')
plt.xlabel('rating')
plt.ylabel('count')
plt.tight_layout()
plt.savefig('rating_counts.png')
plt.close()

a = r.groupby('userId').size()
plt.hist(a,bins=35)
plt.xlabel('movies rated per user')
plt.ylabel('users')
plt.tight_layout()
plt.savefig('ratings_per_user.png')
plt.close()

top=r.movieId.value_counts().head(10)
for movie,count in top.items():
    title=m.loc[m.movieId==movie,'title'].iloc[0]
    print(title,count)

q=r[r.rating>=4]
print(len(q),len(q)/len(r))
u=sorted(r.userId.unique())
d={i:set() for i in u}
for i,j in zip(q.userId,q.movieId):
    d[i].add(j)

# compare how many ratings we kept
plt.bar(['kept','removed'],[len(q),len(r)-len(q)])
plt.tight_layout()
plt.savefig('kept_ratings.png')
plt.close()

# try this to compare different definitions of liked
# for cutoff in [3,3.5,4,4.5,5]:
#     kept=r[r.rating>=cutoff]
#     print(cutoff,len(kept),len(kept)/len(r))
