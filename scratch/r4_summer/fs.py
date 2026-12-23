# fs.py OUT.jpg COLS W SEC...  sheet of kid frames, lens removed
import sys;a=sys.argv;sys.argv=['x'];S='/tmp/claude-0/s/948675706019/scratchpad/';sys.path.insert(0,S);import film,cv2,numpy as np
f='kid';film.lens(f);R=[];w=int(a[3])
for s in a[4:]:
    g,s=(s.split(':') if ':' in s else ('kid',s));film.lens(g);i=cv2.resize(film.film(g,s),(w,w*9//16),interpolation=cv2.INTER_AREA);cv2.putText(i,g+':'+s,(6,22),0,.7,(0,0,0),4);cv2.putText(i,g+':'+s,(6,22),0,.7,(0,255,255),1);R.append(i)
n=int(a[2])
while len(R)%n:R.append(R[0]*0)
cv2.imwrite(a[1],np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,88])
