import cv2,numpy as np,sys
F='/tmp/claude-0/s/948675706019/scratchpad/all/';C='/tmp/claude-0/s/948675706019/scratchpad/chapelcourt/'
S=[int(x) for x in sys.argv[2:]]; r=[]
for s in S:
    a=cv2.resize(cv2.imread(F+f'f_{s//2+1:04d}.jpg'),(640,360)); cv2.putText(a,str(s),(6,350),0,.7,(0,255,255),2); r.append(a)
while len(r)%3: r.append(np.zeros_like(r[0]))
cv2.imwrite(C+sys.argv[1],np.vstack([np.hstack(r[i:i+3]) for i in range(0,len(r),3)]))
