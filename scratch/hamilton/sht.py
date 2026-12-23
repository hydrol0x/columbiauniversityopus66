import cv2,sys,numpy as np
out=sys.argv[1]; col=int(sys.argv[2]); wd=int(sys.argv[3]); T=[]
for s in sys.argv[4:]:
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); im=cv2.resize(im,(wd,wd*9//16),interpolation=cv2.INTER_AREA if wd<640 else cv2.INTER_CUBIC); cv2.putText(im,s,(5,18),0,.6,(0,255,255),2); T.append(im)
while len(T)%col: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+col]) for k in range(0,len(T),col)]))
