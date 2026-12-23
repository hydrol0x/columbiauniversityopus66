# isolated tops 3.3..6.6 m above the ground in the lidar = lamps, signs, poles
import sys,numpy as np
from scipy.spatial import cKDTree
S='/tmp/claude-0/s/948675706019/scratchpad/posts/'; A=np.load(S+'pts.npy'); A=A[A[:,3]!=7]
G=A[A[:,3]==2]; TG=cKDTree(G[:,:2]); 
def ground(x,y):
    i=TG.query_ball_point((x,y),2.5); 
    if len(i)<3: d,i=TG.query((x,y),8)
    return float(np.median(G[i,2]))
B=A[A[:,3]!=2]; d,i=TG.query(B[:,:2],3); h=B[:,2]-np.median(G[i,2],1); ok=(d[:,0]<4); B=B[ok]; h=h[ok]
hi=B[h>2.2]; hh=h[h>2.2]; T=cKDTree(hi[:,:2]); used=np.zeros(len(hi),bool); out=[]
L=[]
for l in open(S+(sys.argv[1] if len(sys.argv)>1 else 'dump5.txt')):
    q=l.split()
    if q[0].startswith(('campus_lamp','plaza_lamp','nyc_lamp','flagpole','camera','phone')): L.append((q[0],float(q[1]),float(q[2])))
XY=np.array([(a,b) for _,a,b in L]); TL=cKDTree(XY)
for k in np.argsort(-hh):
    if used[k] or hh[k]>6.6 or hh[k]<3.3: continue
    n=np.array(T.query_ball_point(hi[k,:2],2.0)); r=np.hypot(hi[n,0]-hi[k,0],hi[n,1]-hi[k,1]); near=n[r<.75]; ring=n[(r>=.75)]
    used[near]=True
    if len(ring)>int(sys.argv[2]) if len(sys.argv)>2 else len(ring)>0: continue
    x,y=hi[near,:2].mean(0); x,y=float(x),float(y); g=ground(x,y); out.append((x,y,g,hi[near,2].max()-g,len(near)))
out.sort()
for x,y,g,H,n in out:
    dd,j=TL.query((x,y)); print('%7.2f %7.2f zg %.2f H %.2f abs %.2f n=%d  %s'%(x,y,g,H,g+H,n,'%s %.2f,%.2f d=%.2f'%(*L[j],dd) if dd<3 else '-'))
