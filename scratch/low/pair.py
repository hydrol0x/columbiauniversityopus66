import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/low'); from ud import u
d,o=sys.argv[1:3]; r=[]
for s in sys.argv[3:]: r.append(np.vstack([cv2.resize(u(s),(1280,720),interpolation=cv2.INTER_CUBIC),cv2.resize(cv2.imread(f'{d}/v{s}.jpg'),(1280,720))]))
cv2.imwrite(o,np.hstack(r))
