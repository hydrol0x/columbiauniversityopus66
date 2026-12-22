import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=sys.argv[2]; r=[]
for s in sys.argv[3:]:
    i=cv2.imread(F+'/%04d.png'%int(s)); cv2.putText(i,s,(6,20),0,.6,(0,255,255),2); r.append(i)
if len(r)%2: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[k:k+2]) for k in range(0,len(r),2)]))
