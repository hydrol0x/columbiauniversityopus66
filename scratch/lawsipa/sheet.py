import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; out,film,a,b,st,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); w=1900//cols; T=[]
for s in range(a,b+1,st):
    i=cv2.imread(f'{S}refvid/{film}/f_{s//2+1:04d}.jpg')
    if i is None: continue
    i=cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(6,22),0,.7,(0,0,0),4); cv2.putText(i,str(s),(6,22),0,.7,(0,255,255),2); T.append(i)
while len(T)%cols: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,88])
