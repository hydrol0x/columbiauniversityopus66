import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
film,a,b,st,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
W=int(sys.argv[6]) if len(sys.argv)>6 else 310; C=int(sys.argv[7]) if len(sys.argv)>7 else 6
T=[]
for s in range(a,b,st):
    i=cv2.imread(f'{S}{film}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4 if W<1000 else 1)
    if i is None: break
    i=cv2.resize(i,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(4,16),0,.5,(0,0,0),3); cv2.putText(i,str(s),(4,16),0,.5,(0,255,255),1); T.append(i)
while len(T)%C: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+C]) for k in range(0,len(T),C)]),[1,82])
