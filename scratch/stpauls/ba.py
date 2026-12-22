"""small bundle adjustment: named parameters with priors, cameras with weak priors, observations (frame, fn(p)->xyz, u, v[, axes])"""
from geo import *
from scipy.optimize import least_squares
def ba(params, cams, obs, sig=.6, zeye=None, verbose=True, camsig=(3,3,.6,6,6,2.)):
    names=list(params); x0=[params[n][0] for n in names]; ps=np.array([params[n][1] for n in names]); fr=list(cams); c0=np.array([[*cams[f][:5],cams[f][6]] for f in fr],float); cs=np.array(camsig)
    def split(x): p=dict(zip(names,x[:len(names)])); C={f:[*x[len(names)+6*i:len(names)+6*i+5],V.FOV,x[len(names)+6*i+5]] for i,f in enumerate(fr)}; return p,C
    def res(x):
        p,C=split(x); r=[]
        for o in obs:
            q,z=proj(o[1](p),C[o[0]]); q=q[0]; d=(q-np.array([o[2] if o[2] is not None else q[0],o[3] if o[3] is not None else q[1]]))/sig
            if z[0]<.2: d=np.array([50.,50.])
            r+=list(d)
        r=np.array(r); r=np.sign(r)*np.sqrt(2*(np.sqrt(1+(r/2)**2)-1))*2          # soft L1
        return np.concatenate([r,(x[:len(names)]-np.array(x0))/ps,((x[len(names):].reshape(-1,6)-c0)/cs).ravel()])
    s=least_squares(res,np.concatenate([x0,c0.ravel()]),x_scale=np.concatenate([np.minimum(ps,1),np.tile([1,1,.5,1,1,1],len(fr))]),max_nfev=200); p,C=split(s.x)
    if verbose:
        try: J=s.jac; cov=np.linalg.inv(J.T@J); e=np.sqrt(np.diag(cov))[:len(names)]
        except Exception: e=np.zeros(len(names))
        print('  '.join(f'{n}={p[n]:.2f}±{q:.2f}' for n,q in zip(names,e)))
        for f in fr: print(f,np.round(C[f],2), 'was',np.round(cams[f],1))
        for o in obs:
            q,z=proj(o[1](p),C[o[0]]); q=q[0]; du=q[0]-(o[2] if o[2] is not None else q[0]); dv=q[1]-(o[3] if o[3] is not None else q[1])
            if math.hypot(du,dv)>1.5: print('   off',o[0],o[4] if len(o)>4 else '',o[2],o[3],'by %.1f %.1f'%(du,dv))
    return p,C
