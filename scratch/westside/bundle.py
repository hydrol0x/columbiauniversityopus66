"""Bundle(vars={name:(init,sigma)}, cams={key:[x,y,z,yaw,pitch,fov,roll,k]}, eye={key:(z,sigma)}, fix={key:'fk'})  add(key,(x,y,z),u,v); refs: number | 'name' | ('name',offset)"""
import numpy as np, json
from pnp import proj, save, load
from scipy.optimize import least_squares
class Bundle:
    def __init__(s,vars,cams,eye={},fov=None,fixk=True,W=3840,H=2160,loss=5.):
        s.v=dict(vars); s.c={k:np.array(list(c)+[0]*(9-len(c)),float) for k,c in cams.items()}; s.eye=eye; s.fov=fov; s.fixk=fixk; s.W,s.H=W,H; s.o=[]; s.loss=loss
    def add(s,key,p,u,v,w=1.): s.o.append((key,p,u,v,w))
    def run(s,verbose=True):
        n=list(s.v); ks=list(s.c); free=[0,1,2,3,4,6]+([] if s.fov else [5])+([] if s.fixk else [7]); t0=[s.v[k][0] for k in n]
        for k in ks:
            if s.fov and k.startswith('oct'): s.c[k][5]=s.fov
            t0+=[s.c[k][i] for i in free]
        t0=np.array(t0,float); nf=len(free)
        def un(t):
            V=dict(zip(n,t)); C={}
            for i,k in enumerate(ks): c=s.c[k].copy(); c[free]=t[len(n)+i*nf:len(n)+(i+1)*nf]; C[k]=c
            return V,C
        def val(V,r): return V[r] if isinstance(r,str) else (V[r[0]]+r[1]) if isinstance(r,tuple) else r
        by={k:[o for o in s.o if o[0]==k] for k in ks}
        def res(t,full=False):
            V,C=un(t); r=[]
            for k in ks:
                if not by[k]: continue
                P=np.array([[val(V,q) for q in o[1]] for o in by[k]]); a,z=proj(P,C[k],s.W,s.H); e=(a-np.array([[o[2],o[3]] for o in by[k]]))*np.array([[o[4]] for o in by[k]]); e[z<.3]=3000; r.append(e)
            if full: return r
            ex=[(V[k]-s.v[k][0])/s.v[k][1]*s.loss for k in n if s.v[k][1]]+[(C[k][2]-z)/sg*s.loss for k,(z,sg) in s.eye.items()]+[C[k][6]*1.0 for k in ks]
            return np.concatenate([np.concatenate(r).ravel(),ex])
        q=least_squares(res,t0,loss='soft_l1',f_scale=s.loss,x_scale='jac',max_nfev=600); V,C=un(q.x); R=res(q.x,True)
        if verbose:
            for k,r in zip([k for k in ks if by[k]],R):
                print(k,np.round(C[k][:8],3),'rms %.1f px'%np.sqrt((r**2).sum(1).mean()))
                for o,e in zip(by[k],r):
                    if np.hypot(*e)>4*s.loss: print('   off',o[1],o[2:4],np.round(e))
            print({k:round(float(x),3) for k,x in V.items()})
        s.V,s.C=V,C; return V,C
    def keep(s): [save(k,c) for k,c in s.C.items()]
