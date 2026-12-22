"""sees.py x y z [maxdist] : film poses that have the point in frame, nearest first"""
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,numpy as np,video_match as v,json,glob
p=np.array(list(map(float,sys.argv[1:4]))); D=float(sys.argv[4]) if len(sys.argv)>4 else 60; R=[]
for f in sorted(glob.glob(F.REF+'*.poses.json')):
    n=os.path.basename(f)[:-11]
    for s in F.poses(n):
        try:
            q=f'{n}:{s}'; ff,ss=F.view(q); F.size(3840,2160); c=F.cam(ff,ss); d=v.basis(c[3],c[4],c[6])@(p-np.array(c[:3])); fo=v.focal(c[5])
            if d[2]<1: continue
            U,V=v.W/2+fo*d[0]/d[2],v.H/2+fo*d[1]/d[2]; r=float(np.linalg.norm(p-np.array(c[:3])))
            if -100<U<3940 and -100<V<2260 and r<D: R.append((r,q,int(U),int(V),np.round(c[:3],1).tolist()))
        except Exception as e: pass
for r in sorted(R)[:40]: print('%.1f %s (%d,%d) %s'%r)
