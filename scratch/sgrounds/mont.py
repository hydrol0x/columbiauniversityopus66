import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/sgrounds/'
d=sys.argv[1]; out=sys.argv[2]; ims=[cv2.resize(cv2.imread(f'{S}{d}/tour_{int(s):04d}.jpg'),(930,1046),interpolation=cv2.INTER_AREA) for s in sys.argv[3:]]
rows=[np.hstack(ims[i:i+2]) if len(ims[i:i+2])==2 else np.hstack([ims[i],np.zeros_like(ims[i])]) for i in range(0,len(ims),2)]
cv2.imwrite(S+out,np.vstack(rows),[1,88])
