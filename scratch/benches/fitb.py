import sys,math,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; from scipy.optimize import least_squares; v=F.v
DEF=dict(L=2.4,D=.6,H=.44,s=1.5,t=.2,d=.55)
def pts(k,q):   # landmark -> local point
    L,D,H,s,t,d=[q[a] for a in('L','D','H','s','t','d')]
    a,b=k[0],k[1:]
    if a=='T': return [L/2*(-1 if 'l' in b else 1), D/2*(-1 if 'f' in b else 1), H]
    x=(-s/2 if a=='L' else s/2 if a=='R' else 0); return [x+t/2*(-1 if 'l' in b else 1), d/2*(-1 if 'f' in b else 1), 0]
def fit(view,z,g,P,fix={},prior=.03,quiet=False):   # g: guess x y yaw
    f,s=view.split(':'); F.size(3840,2160); F.lens(f); c=F.cam(f,s); K=[k for k in DEF if k not in fix]
    q0=dict(DEF,**fix); x0=np.array([*g[:2],math.radians(g[2])]+[q0[k] for k in K]); U=np.array(list(P.values()),float)
    def res(x,full=False):
        q=dict(q0,**dict(zip(K,x[3:]))); A=np.array([pts(k,q) for k in P]); C,S=math.cos(x[2]),math.sin(x[2]); W=np.stack([x[0]+A[:,0]*C-A[:,1]*S,x[1]+A[:,0]*S+A[:,1]*C,z+A[:,2]],1); uv,_=v.project(W,c); r=(uv-U)/3
        return r*3 if full else np.concatenate([r.ravel(),(x[3:]-x0[3:])*prior])
    r=least_squares(res,x0,loss='soft_l1'); x=r.x; q=dict(zip(K,x[3:])); e=np.abs(res(x,True)).max(1)
    if not quiet: print(view,'x %.2f y %.2f yaw %.1f'%(x[0],x[1],math.degrees(x[2])),{k:round(float(w),3) for k,w in q.items()},'err px',dict(zip(P,e.round(1))))
    return x,q
