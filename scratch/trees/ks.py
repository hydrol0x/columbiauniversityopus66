import sys,cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/trees/k4/'; o,d,*N=sys.argv[1:]; R=[]
for n in N:
    I=[cv2.imread(T+k+'/%s.png'%n) for k in d.split(',')]; R.append(np.hstack([cv2.resize(i,(960,720),interpolation=cv2.INTER_AREA) for i in I]))
cv2.imwrite(T+o,np.vstack(R),[1,91])
