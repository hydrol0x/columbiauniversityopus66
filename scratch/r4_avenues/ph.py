import sys,cv2,glob,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/loc/img/'
out,W,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for k in sys.argv[4:]:
    f=glob.glob(S+'*'+k+'*'); i=cv2.imread(f[0]) if f else None
    if i is None: print("bad",k); continue
    h=W*3//4; s=min(W/i.shape[1],h/i.shape[0]); i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.zeros((h,W,3),np.uint8); c[:i.shape[0],:i.shape[1]]=i; cv2.putText(c,k,(4,h-6),0,.6,(0,255,255),2); T.append(c)
while len(T)%C: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+C]) for k in range(0,len(T),C)]),[1,85])
