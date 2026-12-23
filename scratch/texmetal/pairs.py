import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=S+'full/'
if sys.argv[2].startswith('/'): F=sys.argv.pop(2)+'/'
L=[]
for s in sys.argv[2:]:
    i=cv2.imread(F+f'{int(s):04d}.png'); cv2.putText(i,s,(8,24),0,.8,(0,255,255),2); L.append(i)
if len(L)%2: L.append(np.zeros_like(L[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[k:k+2]) for k in range(0,len(L),2)]))
