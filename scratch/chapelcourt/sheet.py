import cv2,sys,numpy as np
o=sys.argv[1]; cols=int(sys.argv[2]); secs=[int(s) for s in sys.argv[3:]]
F='/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'; r=[]
for s in secs:
    i=cv2.imread(F%(s//2+1)); cv2.putText(i,str(s),(4,24),0,.8,(0,255,255),2); r.append(i)
while len(r)%cols: r.append(np.zeros_like(r[0]))
cv2.imwrite(o,np.vstack([np.hstack(r[k:k+cols]) for k in range(0,len(r),cols)]))
