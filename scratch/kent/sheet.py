import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; cols=int(sys.argv[2]); W=int(sys.argv[3]); secs=[int(a) for a in sys.argv[4:]]
ims=[]
for s in secs:
    i=cv2.imread(f'{S}/all/f_{s//2+1:04d}.jpg'); i=cv2.resize(i,(W,W*9//16)); cv2.putText(i,str(s),(6,22),0,.7,(0,0,255),2); ims.append(i)
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[k:k+cols]) for k in range(0,len(ims),cols)]))
