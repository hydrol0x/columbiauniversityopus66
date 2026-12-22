import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, numpy as np, math
v=F.v
def ray(q,U,V):
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); d=np.array([(U-1920)/v.focal(c[5]),(V-1080)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d
def pl(q,U,V,z): o,d=ray(q,U,V); return o+d*(z-o[2])/d[2]
def meet(a,b):
    (p,d),(r,e)=ray(*a),ray(*b); d=d/np.linalg.norm(d); e=e/np.linalg.norm(e); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,r-p,rcond=None)[0]; x,y=p+d*t[0],r+e*t[1]; return (x+y)/2,np.linalg.norm(x-y),t
G=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy')
def gz(x,y,r=1.5): d=np.hypot(G[:,0]-x,G[:,1]-y); k=d<r; return float(np.median(G[k,2])) if k.any() else None
_z=np.load('/tmp/claude-0/s/948675706019/scratchpad/refvid/index.npz')
def seen(q,U,V):
    f,s=F.view(q); i=list(_z[f+'_s']).index(int(s)); return _z[f+'_x'][i,min(89,int(V/24)),min(159,int(U/24))]
def h_at(q,U,V0,V1):
    "height of the point (U,V1) standing over the ground point (U,V0)"
    s=seen(q,U,V0); z=float(s[2]); g=pl(q,U,V0,z); o,d=ray(q,U,V1); t=np.linalg.norm(g[:2]-o[:2])/np.linalg.norm(d[:2]); return g, float(o[2]+d[2]*t-z)
def at(q,U,V,h=.775,z=None):
    "ground place of something whose point at height h above the ground is seen at U V"
    from tmark import gz2
    if z is None:
        o,d=ray(q,U,V); z=o[2]-1.5
        for _ in range(6):
            p=o+d*((z+h)-o[2])/d[2]; g=gz2(float(p[0]),float(p[1])); z=g if g is not None else z
    return pl(q,U,V,z+h)
