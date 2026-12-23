import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/glass2'); sys.argv=[sys.argv[0]]
import stat_ as T
T.pm=40
def hp(i,ax):
    g=cv2.cvtColor(i.astype(np.float32),cv2.COLOR_BGR2GRAY); g=g-cv2.GaussianBlur(g,(0,0),8); return np.clip(g,-10,30)
for q in ['tour:526','kid:938','tour:504','tour:518']:
    f,s=q.split(':'); a=T.rect(T.F.film(*T.F.view(q)),q,3840)
    import os
    p=T.S+f't3/{f}_{int(s):04d}.png'
    if not os.path.exists(p): p=T.S+f't1/{f}_{int(s):04d}.png'
    b=T.rect(cv2.imread(p),q,1920); m=((a==[255,0,255]).all(-1)|(b==[255,0,255]).all(-1)); A=hp(a,0); B=hp(b,0); A[cv2.dilate(m.astype(np.uint8),np.ones((40,40)))>0]=0; B[A==0]=0; best=(-1,)
    for dy in range(-40,41,1):
        for dx in range(-24,25,2):
            M=np.float32([[1,0,dx],[0,1,dy]]); w=cv2.warpAffine(A[::2,::2],np.float32([[1,0,dx/2],[0,1,dy/2]]),(A[::2,::2].shape[1],A[::2,::2].shape[0])); c=(w*B[::2,::2]).sum()/np.sqrt((w**2).sum()*(B[::2,::2]**2).sum())
            if c>best[0]: best=(c,dx/40,dy/40)
    print(q,best)
