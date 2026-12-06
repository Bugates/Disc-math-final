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

# try this to look at only the lower ratings
# low=r[r.rating<3]
# low.rating.value_counts().sort_index().plot(kind='bar')
# plt.xlabel('rating below three')
# plt.tight_layout()
# plt.savefig('low_ratings.png')
# plt.close()
