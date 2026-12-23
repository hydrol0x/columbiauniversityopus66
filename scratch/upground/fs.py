# fs.py OUT.jpg sec ... : film stills 2 across (local, no render)
import sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/tour/'
def g(t):
    i=cv2.resize(cv2.imread(f'{S}f_{int(t)//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_2),(960,540),interpolation=cv2.INTER_AREA); cv2.putText(i,t,(8,30),0,1,(0,0,0),4); cv2.putText(i,t,(8,30),0,1,(0,255,255),2); return i
ts=sys.argv[2:]; im=list(ThreadPoolExecutor(3).map(g,ts))
while len(im)%2: im.append(im[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[k:k+2]) for k in range(0,len(im),2)]),[1,88])
