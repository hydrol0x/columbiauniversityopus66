import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; f,a,b,st,cols=sys.argv[1],*map(int,sys.argv[2:6]); W=int(sys.argv[6]) if len(sys.argv)>6 else 320
import os
T=[]
for s in range(a,b,st):
    p=S+f'refvid/{f}/f_{s//2+1:04d}.jpg'
    if not os.path.exists(p): break
    i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_8 if W<=480 else cv2.IMREAD_REDUCED_COLOR_2); i=cv2.resize(i,(W,W*i.shape[0]//i.shape[1]),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(4,18),0,.6,(0,0,0),3); cv2.putText(i,str(s),(4,18),0,.6,(0,255,255),1); T.append(i)
while len(T)%cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(S+f'low4k/sheets/{f}_{a}.jpg',np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,88])
