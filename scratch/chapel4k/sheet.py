import sys,cv2,numpy as np
# sheet.py OUT FILM A B STEP COLS W
o,f,a,b,st,c,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
T=[]
for k in range(a,b+1,st):
    i=cv2.imread(f'{R}{f}/f_{k:04d}.jpg')
    if i is None: continue
    i=cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,str(k),(4,18),0,.6,(0,255,255),2); T.append(i)
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[1,88])
