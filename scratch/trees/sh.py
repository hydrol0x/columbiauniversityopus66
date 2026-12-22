"""sh.py OUT cols scale SEC.. plain contact sheet from raw frames"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
from geo import *
a=sys.argv; n=int(a[2]); k=float(a[3]); R=[]
for s in a[4:]:
    i=cv2.resize(frame(float(s)),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); cv2.putText(i,('' if float(s) in PS else '-')+s,(6,24),0,.8,(0,0,255),2); R.append(i)
while len(R)%n: R.append(R[0]*0)
cv2.imwrite(a[1],np.vstack([np.hstack(R[k:k+n]) for k in range(0,len(R),n)]),[1,90])
