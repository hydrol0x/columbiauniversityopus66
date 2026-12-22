import cv2,sys,numpy as np,glob
f,step,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; t=[]
for i in range(a,b,step):
    p=f'/tmp/claude-0/s/948675706019/scratchpad/refvid/{f}/f_{i:04d}.jpg'; im=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_8)
    if im is None: continue
    im=cv2.resize(im,(240,135)); cv2.putText(im,str((i-1)*2),(4,16),0,.5,(0,255,255),1); t.append(im)
while len(t)%8: t.append(np.zeros((135,240,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(t[k:k+8]) for k in range(0,len(t),8)]),[1,85])
