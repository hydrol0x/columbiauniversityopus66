import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
out=sys.argv[1]; cols=int(sys.argv[2]); L=[]
for s in sys.argv[3:]:
    i=cv2.imread(S+f'all/f_{int(s)//2+1:04d}.jpg'); cv2.putText(i,s,(8,24),0,.8,(0,255,255),2); L.append(i)
while len(L)%cols: L.append(np.zeros_like(L[0]))
cv2.imwrite(out,np.vstack([np.hstack(L[k:k+cols]) for k in range(0,len(L),cols)]))
