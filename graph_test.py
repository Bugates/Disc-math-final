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

# try this to compare triangles with groups of four
# for group in combinations(g,4):
#     if is_clique(group):
#         print(group)
