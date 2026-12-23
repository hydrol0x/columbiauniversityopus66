# fs.py OUT COLS sec sec ...: the film alone, small, with camera
import sys,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
F.size(3840,2160); F.lens('tour'); P=F.poses('tour'); r=[]
for s in sys.argv[3:]:
    i=cv2.resize(F.film('tour',s),(960,540),interpolation=cv2.INTER_AREA); c=P.get(s); cv2.putText(i,s+(' (%.1f %.1f) %.0f'%(c[0],c[1],c[3]) if c else ' -'),(8,28),0,.9,(0,255,255),2); r.append(i)
n=int(sys.argv[2]); r+= [np.zeros_like(r[0])]*(-len(r)%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[k:k+n]) for k in range(0,len(r),n)]),[1,88])
