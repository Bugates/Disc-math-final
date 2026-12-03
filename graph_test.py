g = {1:{2,3,4},2:{1,3,4},3:{1,2,4,5},4:{1,2,3,6},5:{3,6},6:{4,5}}
print(g)
total=0
for neighbors in g.values():
    total+=len(neighbors)
print('edges',total//2)

# try this to check the degree of each vertex
# for v in g:
#     print(v,len(g[v]))
