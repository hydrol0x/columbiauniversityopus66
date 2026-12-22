import cv2,sys,numpy as np
out=sys.argv[1];secs=[int(s) for s in sys.argv[2:]]
T=[]
for s in secs:
    i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)); i=cv2.resize(i,(480,270)); cv2.putText(i,str(s),(5,20),0,.6,(0,255,255),2); T.append(i)
while len(T)%4: T.append(np.zeros((270,480,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+4]) for k in range(0,len(T),4)]))
