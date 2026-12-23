import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; o=sys.argv[1]; n=int(sys.argv[2]); W=int(sys.argv[3]); im=[]
for q in sys.argv[4:]:
    f,s=q.split(':'); i=cv2.imread(f'{S}refvid/{f}/f_{int(s)//2+1:04d}.jpg'); i=cv2.resize(i,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,q,(8,28),0,.9,(0,255,255),2); im.append(i)
while len(im)%n: im.append(im[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(im[k:k+n]) for k in range(0,len(im),n)]),[1,85])
