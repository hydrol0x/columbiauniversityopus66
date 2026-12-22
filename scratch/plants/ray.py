# ray.py VIEW Z U,V U,V ... : where the pixel's line of sight meets the height Z
import sys,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.size(3840,2160)
f,s=F.view(sys.argv[1]); c=F.cam(f,s); z=float(sys.argv[2])
for q in sys.argv[3:]:
    p=np.array([[*map(float,q.split(','))]]); a=v.unproject(p,np.array([1.]),c)[0]-np.array(c[:3]); t=(z-c[2])/a[2]; print(q,np.round(np.array(c[:3])+a*t,2) if t>0 else 'above')
