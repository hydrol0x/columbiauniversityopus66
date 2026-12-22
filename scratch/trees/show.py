"""show.py OUT.jpg DIR SEC... : [footage | render] rows two pairs wide; DIR may be a,b to compare"""
import sys,cv2,numpy as np
B='/tmp/claude-0/s/948675706019/scratchpad/trees/'
o,d,*s=sys.argv[1:]; per=2
if s[0].startswith('-'): per=int(s[0][1:]); s=s[1:]
R=[]
for q in s:
    I=[cv2.imread(B+'u/%s.png'%q)]+[cv2.imread(B+k+'/%s.png'%q) for k in d.split(',')]; p=np.hstack([i if i is not None else np.zeros((360,640,3),np.uint8) for i in I]); cv2.putText(p,q,(6,22),0,.7,(0,0,0),4); cv2.putText(p,q,(6,22),0,.7,(0,255,255),2); p[:,::640][:, 1:]=255; R.append(p)
while len(R)%per: R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[k:k+per]) for k in range(0,len(R),per)]),[1,90])
