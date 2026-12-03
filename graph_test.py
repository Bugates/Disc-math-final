from itertools import combinations

g = {1:{2,3,4},2:{1,3,4},3:{1,2,4,5},4:{1,2,3,6},5:{3,6},6:{4,5}}
print(g)
total=0
for neighbors in g.values():
    total+=len(neighbors)
print('edges',total//2)

# check if everyone in the group is connected
def is_clique(group):
    for a,b in combinations(group,2):
        if b not in g[a]:
            return False
    return True

for a in combinations(g,3):
    if is_clique(a):
        print(a)

best = ()
for k in range(1,len(g)+1):
    for a in combinations(g,k):
        if is_clique(a) and len(a)>len(best):
            best=a
print('largest',best)

# a clique can be maximal without being the largest one
for k in range(1,len(g)+1):
    for a in combinations(g,k):
        if is_clique(a) and not any(is_clique(a+(v,)) for v in g if v not in a):
            print('maximal',a)

# try this to check if a triangle can be extended
# triangle=(1,2,3)
# for v in g:
#     if v not in triangle:
#         print(v,is_clique(triangle+(v,)))
