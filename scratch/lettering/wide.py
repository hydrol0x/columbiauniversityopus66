# wide.py OUT W DIR sec x0 y0 x1 y1 ... : film above, ours below (4K pixel boxes), or film only with DIR=-
import sys,os; O='/tmp/claude-0/s/948675706019/scratchpad/lettering/'
A=sys.argv[1:]; sys.argv=['x','list']
sys.path.insert(0,O); import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import let
import cv2,numpy as np
W=int(A[1]); D=A[2]; R=[]
for k in range(3,len(A),5):
    s,x0,y0,x1,y1=map(int,A[k:k+5]); f=let.film(s); q=[f] if D=='-' else [f,cv2.imread(f'{D}/t{s:04d}.jpg')]
    for i,g in enumerate(q):
        if g is None: continue
        c=g[y0:y1,x0:x1]; h=int(W*(y1-y0)/(x1-x0)); c=cv2.resize(c,(W,h),interpolation=cv2.INTER_CUBIC if W>x1-x0 else cv2.INTER_AREA); cv2.putText(c,f'{s}s '+('film' if i==0 else 'ours'),(8,24),0,.8,(0,0,0),4); cv2.putText(c,f'{s}s '+('film' if i==0 else 'ours'),(8,24),0,.8,(0,255,255),2); R.append(c)
cv2.imwrite(A[0],np.vstack(R),[1,90]); print([r.shape[:2] for r in R])
