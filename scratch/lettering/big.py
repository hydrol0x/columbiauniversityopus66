import cv2,numpy as np,sys; cv2.setNumThreads(1); S='/tmp/claude-0/s/948675706019/scratchpad/'
o,c,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for q in sys.argv[4:]:
    p=q.split(':'); i=cv2.imread(S+f'refvid/{p[0]}/f_{int(p[1])//2+1:04d}.jpg'); 
    if i is None: continue
    x0,y0,x1,y1=[int(t) for t in p[2:6]] if len(p)>3 else (0,0,i.shape[1],i.shape[0]); i=i[y0:y1,x0:x1]; h=int(W*9/16); s=min(W/i.shape[1],h/i.shape[0]); i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); t=np.zeros((h,W,3),np.uint8); t[:i.shape[0],:i.shape[1]]=i; cv2.putText(t,':'.join(p[:2]),(5,18),0,.6,(0,0,0),4); cv2.putText(t,':'.join(p[:2]),(5,18),0,.6,(0,255,255),1); T.append(t)
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[1,88])
