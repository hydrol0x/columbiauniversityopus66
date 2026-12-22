# cut.py OUT.jpg cols W  film:sec:u:v:w ...   tiles at width W, 4:3-ish
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; o,n,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); H=int(W*float(__import__('os').environ.get('ASP','.62'))); T=[]
for q in sys.argv[4:]:
    f,s,u,v,w=q.split(':'); s,u,v,w=int(s),float(u),float(v),float(w); i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg'); k=i.shape[1]/3840; a=W/w/k; M=np.float32([[a,0,W/2-u*k*a],[0,a,H/2-v*k*a]]); t=cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_AREA if a<1 else cv2.INTER_CUBIC) if a>=.5 else cv2.resize(cv2.warpAffine(i,np.float32([[1,0,w*k/2-u*k],[0,1,w*k/2*H/W-v*k]]),(int(w*k),int(w*k*H/W))),(W,H),interpolation=cv2.INTER_AREA)
    cv2.putText(t,q,(5,16),0,.5,(0,0,0),3); cv2.putText(t,q,(5,16),0,.5,(0,255,255),1); T.append(t)
while len(T)%n: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[a:a+n]) for a in range(0,len(T),n)]),[1,92])
