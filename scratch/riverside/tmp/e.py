import sys;sys.path.insert(0,'riverside/scripts')
from ov import *
from shapely.ops import unary_union
import json
R=json.load(open('riverside/out/riverside.json'))
pk={p['name']:unary_union([shapely.Polygon(r[0],r[1:]) for r in p['polys']]) for p in R['parkway']}
for y in(-600,-300,-250,-35,80,150,340,560,660):
    print(y,{k:[(round(a.bounds[0],1),round(a.bounds[2],1)) for a in (getattr(g.intersection(shapely.LineString([(-640,y),(-400,y)])),'geoms',None) or [g.intersection(shapely.LineString([(-640,y),(-400,y)]))]) if not a.is_empty] for k,g in pk.items()})
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy');X=np.array(A[:,0]);Y=np.array(A[:,1])
C=np.array(A[:,3]);m=(X>-566)&(X<-488)&(H>6.5)&(H<14)&(C!=7)&(abs(Y)<700);P=np.c_[X[m],Y[m],H[m]]
from scipy.spatial import cKDTree
t=cKDTree(P[:,:2]);n5=np.array([len(q) for q in t.query_ball_point(P[:,:2],4)]);n1=np.array([len(q) for q in t.query_ball_point(P[:,:2],1.6)])
k=(n5<45)&(n1>=3)&(n1>.55*n5);Q=P[k]
import scipy.cluster.hierarchy as h
L=h.fcluster(h.linkage(Q[:,:2],'single'),1.8,'distance');out=[]
for c in range(1,L.max()+1):
    q=Q[L==c]
    if len(q)>=3 and np.ptp(q[:,1])<3.5: out.append((q[:,1].mean(),q[:,0].mean(),np.ptp(q[:,0]),q[:,2].max(),len(q)))
for o in sorted(out): print(*[round(float(v),1) for v in o],end=' | ')
