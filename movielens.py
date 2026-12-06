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

# average rating is another way of looking at this
# r.groupby('userId').rating.mean().hist()

top=r.movieId.value_counts().head(10)
for movie,count in top.items():
    title=m.loc[m.movieId==movie,'title'].iloc[0]
    print(title,count)

# try this to check whether activity and average rating look related
# activity=r.groupby('userId').size()
# average=r.groupby('userId').rating.mean()
# plt.scatter(activity,average,s=5,alpha=.4)
# plt.xlabel('ratings per user')
# plt.ylabel('average rating')
# plt.savefig('activity_vs_average.png')
# plt.close()
