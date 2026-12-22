# every lamp of features/layout: lidar points near it, their top above ground and centroid
import sys,re,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/posts/'; A=np.load(S+'pts.npy'); W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c/'
from scipy.spatial import cKDTree
T=cKDTree(A[:,:2]); L=[]
for l in open(S+(sys.argv[1] if len(sys.argv)>1 else 'dump5.txt')):
    q=l.split()
    if q[0].startswith(('campus_lamp','plaza_lamp')): L.append((q[0],float(q[1]),float(q[2]),float(q[3])))
R=float(sys.argv[2]) if len(sys.argv)>2 else 2.2
for n,x,y,z in sorted(L):
    P=A[T.query_ball_point((x,y),R)]; g=P[P[:,3]==2][:,2]; zg=np.median(g) if len(g) else z
    H=P[(P[:,2]>zg+1.2)&(P[:,2]<zg+7)&(P[:,3]!=7)]; top=P[:,2].max()-zg if len(P) else 0
    s=''
    if len(H):
        # highest point under 6 m and its neighbours within .35 m
        h=H[H[:,2]<zg+5.9]
        if len(h):
            i=h[h[:,2].argmax()]; q=h[np.hypot(h[:,0]-i[0],h[:,1]-i[1])<.4]; s='top %.2f at %.2f,%.2f (off %+.2f %+.2f) n=%d z %s'%(i[2]-zg,q[:,0].mean(),q[:,1].mean(),q[:,0].mean()-x,q[:,1].mean()-y,len(q),' '.join('%.1f'%v for v in sorted(q[:,2]-zg)[::-1][:7]))
    print('%-18s %7.2f %7.2f zg %.2f(%.2f) above %d maxall %.1f | %s'%(n,x,y,zg,z,len(H),top,s))
