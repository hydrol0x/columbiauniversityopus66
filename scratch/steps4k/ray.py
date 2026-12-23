# ray.py view plane(x|y|z)=value px py ...  (4K pixels of the straightened film)
import sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
f,s=sys.argv[1].split(':'); F.lens(f); F.size(3840,2160); c=F.cam(f,s); b=F.v.basis(*c[3:5],c[6]); ax,val=sys.argv[2].split('='); i='xyz'.index(ax); val=float(val); foc=2160/2/np.tan(np.radians(c[5])/2)
print('cam',np.round(c,2))
for a in sys.argv[3:]:
    x,y=map(float,a.split(',')); r,u,d=None,None,None
    B=np.array(b); 
    # rows: right, down/up, forward whatever; test
    v=B; q=v[0]*(x-1920)/foc+v[1]*(y-1080)/foc+v[2]; t=(val-c[i])/q[i]; print(a,np.round(np.array(c[:3])+q*t,2))
