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

a,b=u[0],u[1]
print('overlap',len(d[a]&d[b]))
print('all movies',len(d[a]|d[b]))

# another possibility is dividing by the smaller list
# print(len(d[a]&d[b])/min(len(d[a]),len(d[b])))

for i in u[:5]:
    for j in u[:5]:
        if i<j:
            print(i,j,len(d[i]&d[j]))

# try this to look at users who have a lot of liked movies
# counts=sorted([(u0,len(d[u0])) for u0 in u],key=lambda x:x[1],reverse=True)
# print(counts[:10])
