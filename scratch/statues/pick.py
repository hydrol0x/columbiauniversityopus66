import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; out=sys.argv[1]; c=int(sys.argv[2]); T=[]
for s in sys.argv[3:]:
    s=int(s); im=cv2.imread(S+'all/f_%04d.jpg'%(s//2+1)); cv2.putText(im,str(s),(6,24),0,.8,(0,255,255),2); T.append(im)
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
