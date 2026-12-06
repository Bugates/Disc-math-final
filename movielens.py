from pathlib import Path
import pandas as pd

p=Path('ml-latest-small')
r=pd.read_csv(p/'ratings.csv')
m=pd.read_csv(p/'movies.csv')
print(r.head())
print('ratings',len(r))
print('users',r.userId.nunique())
print('movies',len(m))

# try this to check the range of ratings
# print(r.rating.min(),r.rating.max())
# print(r.isna().sum())
