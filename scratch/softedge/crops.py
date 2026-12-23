import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
# out cols W H film:sec:u:v ...
out,cols,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); T=[]
for q in sys.argv[5:]:
    p=q.split(':'); f,s,u,v=p[0],int(p[1]),int(p[2]),int(p[3]); z=float(p[4]) if len(p)>4 else 1
    i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg'); h,w=i.shape[:2]; 
    if w<3000: i=cv2.resize(i,(3840,2160)); h,w=2160,3840
    cw,ch=int(W/z),int(H/z); x=min(max(0,u-cw//2),w-cw); y=min(max(0,v-ch//2),h-ch); c=i[y:y+ch,x:x+cw]; c=cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC)
    cv2.putText(c,q,(8,28),0,.8,(0,0,0),4); cv2.putText(c,q,(8,28),0,.8,(0,255,255),2); T.append(c)
while len(T)%cols: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,92])
