import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/east'); import bld
B=bld.L(); b=B[1082706]
def near(P,x0,x1,y0,y1): return all(x0<=a[0]<=x1 and y0<=a[1]<=y1 for a in P)
for t,P in b['s']:
    if t=='R' and near(P,160,182,-464,-400) : print('R z%.1f'%P[0][2],[(round(a[0],1),round(a[1],1)) for a in P])
import collections
W=collections.defaultdict(list)
for t,P in b['s']:
    if t=='W' and near(P,155,183,-466,-398):
        xs=sorted(set(a[0] for a in P)); ys=sorted(set(a[1] for a in P)); zs=[a[2] for a in P]
        k=(round(P[0][0],1),round(P[0][1],1),round(P[1][0],1),round(P[1][1],1)) 
        W[(round(min(xs),1),round(max(xs),1),round(min(ys),1),round(max(ys),1))].append((round(min(zs),1),round(max(zs),1)))
for k in sorted(W,key=lambda k:(k[2],k[0])): print(k,W[k])
