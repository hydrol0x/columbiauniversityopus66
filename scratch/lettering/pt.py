# pt.py SEC u v [u v ...] : what our render shows at that pixel of a solved second
import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import tri
s=sys.argv[1]; z=np.load(f'/tmp/claude-0/s/948675706019/scratchpad/full/{int(s):04d}.npz')['z']/50.
a=list(map(float,sys.argv[2:]))
for u,v in zip(a[::2],a[1::2]):
    p,d=tri.ray(int(s),u,v); f=tri.v.basis(*[tri.P[s][i] for i in (3,4,6)]); fw=f[2]; Z=z[int(v),int(u)]; t=Z/float(d@fw); print((u,v),'depth',Z,'planar->',np.round(p+d*t,2),'ray->',np.round(p+d*Z,2))
