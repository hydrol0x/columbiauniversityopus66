# Curl as an untwisted square bar: curvature (in the bar's own two axes) runs smoothly from knot to knot; ends start from the measured east face
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sp.py').read())
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.optimize import least_squares
M=int(os.environ.get('MK','11')); H=.612
frames71=frames
def frames(x,n=64):
    p=E0+np.array(x[0:3])*.1; u,w=basis(dE); R=rot(dE,rollE+x[5]*.1); u=R@u; w=np.cross(u,dE)
    A=rot(u,x[3]*.1)@rot(w,x[4]*.1); d=A@dE; u=A@u; w=np.cross(u,d); L=x[6]; k=np.reshape(x[7:7+2*M],(M,2)); tw=np.r_[0,x[7+2*M:10+2*M],0]
    s=np.linspace(0,L,n); ks=CubicSpline(np.linspace(0,L,M),k,bc_type='natural')(s+L/n/2); ts=np.interp(s,np.linspace(0,L,5),tw); h=L/(n-1); c=[p];U=[u];W=[w];D_=[d]
    for i in range(n-1):
        om=(np.cross(d,u)*ks[i,0]+np.cross(d,w)*ks[i,1]); a=np.linalg.norm(om)*h
        r=rot(om/np.linalg.norm(om),a/2) if a>1e-9 else np.eye(3); dm=r@d; p=p+dm*h*(1-a*a/24); R=r@r; d=R@d; u=R@u; u=rot(d,ts[i]*h)@u; d=nz(d); u=nz(u-d*(u@d)); w=np.cross(u,d); c.append(p);U.append(u);W.append(w);D_.append(d)
    return np.array(c),np.array(U),np.array(W),np.array(D_),k,tw,L
def chain(x): c,U,W,d,k,tw,L=frames(x); return list(zip(c,U,W)),H
def extra(x,Q):
    c,U,W,d,k,tw,L=frames(x); er=np.degrees(roll_err((U[-1],W[-1]),Wc)); ew=np.linalg.norm(c[-1]-W0); ed=np.degrees(np.arccos(np.clip(d[-1]@dW,-1,1)))
    pen=.02*(er/8)**2+.02*(ew/.12)**2+.02*(ed/8)**2+.02*np.sum(np.square(x[0:3]))+.02*np.sum(np.square(x[3:6]))
    kk=np.linalg.norm(k,axis=1); dk=np.diff(k,axis=0); pen+=.010*np.mean((dk**2).sum(1))+.012*np.mean((np.diff(k,2,axis=0)**2).sum(1))+.05*np.mean(tw**2)*3+.15*np.mean(np.maximum(0,kk*H*1.42-1.02)**2)
    return pen+.5*max(0,46.25-Q[...,2].min())
def seedfrom(fn):
    c,U,W,d=[np.array(a) for a in frames71(np.load(D+fn),160)[:4]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; L=s[-1]
    def res(x):
        c2,U2,W2,d2,k,tw,L2=frames(x); t=np.linspace(0,L,len(c2)); C=np.stack([np.interp(t,s,c[:,i]) for i in range(3)],1); Uu=np.stack([np.interp(t,s,U[:,i]) for i in range(3)],1); Dd=np.stack([np.interp(t,s,d[:,i]) for i in range(3)],1)
        roll=np.sin(2*np.arctan2((Uu*W2).sum(1),(Uu*U2).sum(1)))
        return np.r_[(c2-C).ravel()*2,(d2-Dd).ravel()*.5,roll*float(os.environ.get('WR','.5')),(L2-L),np.array(x[0:6])*.4,tw*2,np.diff(k,2,axis=0).ravel()*.12]
    # start: curvature read off the spline in the untwisted frame
    x=np.zeros(10+2*M); x[6]=L; best=None
    for it in range(3):
        rg=np.random.default_rng(it); y=x.copy(); y[7:7+2*M]=rg.normal(0,.2,2*M)
        # progressive: first the untwisted transport of the tangent
        dk=np.gradient(d,s,axis=0); c0,U0,W0_,d0,*_=frames(x); u=U0[0]; us=[u]
        for a,b in zip(d,d[1:]):
            ax=np.cross(a,b); q=np.linalg.norm(ax); u=rot(ax/q,np.arctan2(q,a@b))@u if q>1e-9 else u; u=nz(u-b*(u@b)); us.append(u)
        us=np.array(us); ws=np.cross(us,d); ku=(dk*us).sum(1); kw=(dk*ws).sum(1); t=np.linspace(0,L,M); ker=np.exp(-.5*((s[None]-t[:,None])/(L/M*.45))**2); ker/=ker.sum(1,keepdims=True); y[7:7+2*M]+=0; y[7:7+2*M]=np.stack([ker@ku,ker@kw],1).ravel()+rg.normal(0,.05*it,2*M)
        r=least_squares(res,y,max_nfev=60); 
        if best is None or r.cost<best.cost: best=r
    return best.x,best.cost,np.abs(res(best.x)).max()
