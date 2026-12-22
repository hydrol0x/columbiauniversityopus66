import cv2,numpy as np,sys; cv2.setNumThreads(1); S='/tmp/claude-0/s/948675706019/scratchpad/'
o,f,a,b,st,c,W=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); T=[]
for s in range(a,b,st):
    i=cv2.imread(S+f'refvid/{f}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_8)
    if i is None: break
    i=cv2.resize(i,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(3,12),0,.42,(0,0,0),3); cv2.putText(i,str(s),(3,12),0,.42,(0,255,255),1); T.append(i)
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[1,85]); print(len(T))
