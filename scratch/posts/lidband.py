# compact clusters whose top is 3.7..4.6 m with nothing else in the band 2.4..5.0 within 1.6 m (canopy above allowed)
import sys,numpy as np
from scipy.spatial import cKDTree
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/posts/pts.npy'); A=A[A[:,3]!=7]
G=A[A[:,3]==2]; TG=cKDTree(G[:,:2]); B=A[A[:,3]!=2]; d,i=TG.query(B[:,:2],3); h=B[:,2]-np.median(G[i,2],1)
m=(h>2.4)&(h<5.0); P=B[m]; H=h[m]; T=cKDTree(P[:,:2]); used=np.zeros(len(P),bool); out=[]
L=[l.split() for l in open('dump5.txt')]; L=[(q[0],float(q[1]),float(q[2])) for q in L if q[0].startswith(('campus_lamp','plaza'))]; TL=cKDTree([(a,b) for _,a,b in L])
R=float(sys.argv[1]); K=int(sys.argv[2])
for k in np.argsort(-H):
    if used[k] or not 3.7<H[k]<4.6: continue
    n=np.array(T.query_ball_point(P[k,:2],R)); r=np.hypot(P[n,0]-P[k,0],P[n,1]-P[k,1]); near=n[r<.6]; ring=n[r>=.6]; used[near]=True
    if len(ring)>K: continue
    x,y=P[near,:2].mean(0); out.append((x,y,H[k],len(near),np.ptp(H[near])))
for x,y,H_,n,sp in sorted(out):
    if x<-116 or x>112: continue
    dd,j=TL.query((x,y)); print('%7.2f %7.2f H %.2f n=%d sp %.1f  %s d=%.2f (%.1f %.1f)'%(x,y,H_,n,sp,L[j][0][7:],dd,L[j][1],L[j][2]))
