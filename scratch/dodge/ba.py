"""bundle: each point coordinate is a number, a name, or (name, offset) with unknown names solved jointly"""
from solve import *
def ba(picks,init,params,ground,prior=None,verbose=True,fs=1.0,rollw=.5,free=None,eyew=12):
    secs=sorted(picks); names=sorted(params); prior=prior or {}
    x0=[]
    for s in secs: x,y,yw,p=init[s][:4]; x0+=[x,y,1.65,yw,p,init[s][4] if len(init[s])>4 else 0]
    x0+=[params[n] for n in names]; n0=6*len(secs); ix={n:n0+i for i,n in enumerate(names)}
    val=lambda q,v: q({n:v[ix[n]] for n in names}) if callable(q) else v[ix[q]] if isinstance(q,str) else (v[ix[q[0]]]+q[1]*(v[ix[q[2]]] if len(q)>2 else 1) if isinstance(q,tuple) else q)
    def cam(v,i): return [v[6*i],v[6*i+1],ground(v[6*i],v[6*i+1])+v[6*i+2],*v[6*i+3:6*i+6]]
    def res(v,raw=False):
        r=[];out={}
        for i,s in enumerate(secs):
            P=[[val(a[2],v),val(a[3],v),val(a[4],v)] for a in picks[s]]; uv,z=project(P,cam(v,i)); d=np.array([[uv[j][0]-a[0] if a[0] is not None else 0,uv[j][1]-a[1] if a[1] is not None else 0] for j,a in enumerate(picks[s])]); d[z<.3]=100; out[s]=d
            w=np.array([a[5] if len(a)>5 else 1 for a in picks[s]])[:,None]; r+=list((d*w).ravel()); r+=[(v[6*i+2]-1.65)*eyew,v[6*i+5]*rollw]
        for n,(m,sg) in prior.items(): r.append((v[ix[n]]-m)/sg)
        return out if raw else np.array(r)
    o=least_squares(res,x0,loss='soft_l1',f_scale=fs,x_scale='jac',max_nfev=3000); v=o.x; C={s:cam(v,i) for i,s in enumerate(secs)}; L={n:float(v[ix[n]]) for n in names}
    if verbose:
        print('cost',round(o.cost,2)); R=res(v,True)
        for i,s in enumerate(secs): print(s,[round(float(q),2) for q in C[s]],'eye',round(float(v[6*i+2]),2)); print('   ',' '.join(f"{(a[6] if len(a)>6 else j)}({d[0]:.1f},{d[1]:.1f})" for j,(a,d) in enumerate(zip(picks[s],R[s]))))
        print({k:round(x,2) for k,x in L.items()})
    return C,L
