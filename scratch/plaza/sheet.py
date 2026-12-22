import sys,cv2,numpy as np
# sheet.py OUT FILM s0 s1 step cols w
o,f=sys.argv[1:3]; s0,s1,st,c,w=map(int,sys.argv[3:8]); r=[]
for s in range(s0,s1,st):
    i=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/refvid/{f}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4)
    if i is None: continue
    i=cv2.resize(i,(w,w*i.shape[0]//i.shape[1]),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(4,16),0,.5,(0,255,255),1); r.append(i)
while len(r)%c: r.append(r[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(r[k:k+c]) for k in range(0,len(r),c)]),[1,88])
