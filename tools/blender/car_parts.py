"""Parts that stand on the body of a car: door handles, mirrors. Own shapes, built from a few numbers"""
import numpy as np; from car_mesh import *; from car_shell import BODY,GLASS,BLACK,DARK,STEEL,MIRROR
def handle(S,y,z,L=.215,h=.034,n=64,m=36,lock=False):
    """pull handle along the car: two feet on the door, the bar between them free, so that a hand fits behind. The rear foot is a cap of its own
    with a parting line; lock: a key cylinder in that cap (driver's door only, so it comes back in a list of its own)"""
    def rings(a,b,k,ends):
        t=np.linspace(-1,1,k); t=.5*(a+b)+.5*(b-a)*np.sin(.5*np.pi*t); P=np.stack([np.full(k,.86),y+.5*L*t,z+.006*t],1); q=S.find(P,(1,2)); P,N=S.at(S.find(P,(1,2))),S.nrm0(q); N0=S.nrm0(S.find([[.86,y,z]],(1,2))); N=nm(N0*.8+N*.2); P0=S.ev(q); u=np.abs(t)
        o=.036*np.maximum(1-u**6,0)**.5-.004; i=.0215*np.clip(1-(u/.80)**4,-1,1)-.003*(u>.78); hh=h*(.80+.20*(1-u**2))*np.clip(1-u**9,.0004,1)**.5; Up=nm(np.cross(nm(np.gradient(P0,axis=0)),N)); Up*=np.sign(Up[:,2:]); a_=np.linspace(0,2*np.pi,m,endpoint=False); C=P0+N*(.5*(o+i))[:,None]; th=np.maximum(o-i,.001)
        W=C[:,None]+N[:,None]*(.5*th[:,None]*sq(np.cos(a_),.62))[...,None]+Up[:,None]*(.5*hh[:,None]*sq(np.sin(a_),.72))[...,None]; T_=nm(np.gradient(C,axis=0))
        for e,j,sg in ends: r=W[j]; c=r.mean(0); f=lambda w,d:(c+(r-c)*(1-w/np.linalg.norm(r-c,axis=1).max())+T_[j]*sg*d)[None]; X=[f(0.,0.),f(.0004,.0004),f(.0012,.0006)]; W=np.r_[W[:-1],*X] if j==-1 else np.r_[*X[::-1],W[1:]]
        return closed(W,C.mean(0)),C,N
    g,_,_=rings(-1,.52,n,[(0,-1,1)]); c,C,N=rings(.535,1,n//3,[(0,0,-1)]); o=[(BODY,g),(BODY,c)]
    if not lock: return o
    k=len(C)//3; p,nn=C[k],N[k]; p=S.at(S.find(p[None]))[0]; t=nm(np.cross(nn,[0,0,1.])); v=np.cross(t,nn); hgt=((c[0]-p)@nn)[np.linalg.norm((c[0]-p)-((c[0]-p)@nn)[:,None]*nn,axis=1)<.012].max(); a=np.linspace(0,2*np.pi,24,endpoint=False); ring=lambda r,d:p+nn*(hgt+d)+r*(np.cos(a)[:,None]*t+np.sin(a)[:,None]*v)
    slot=lambda s,d:p+nn*(hgt+d)+np.array([[-.0008,-.0032],[.0008,-.0032],[.0008,.0032],[-.0008,.0032]])@np.stack([t,v])*s
    return o,[(BLACK,closed(np.stack([ring(.0074,-.004),ring(.0074,.0002),ring(.0066,.0003)]),p)),(STEEL,closed(np.stack([ring(.0062,-.004),ring(.0062,.0006),ring(.0056,.0010),ring(.002,.0010)]),p)),(BLACK,closed(np.stack([slot(1,-.002),slot(1,.0012)]),p))]
def mirror(S,foot,size=(.212,.140,.112),at=(.968,-.640,1.040),n=40,m=72,wedge=False):
    """door mirror. The shell in the colour of the car has a round front; behind a parting line follows a dark frame, the glass lies deep in it.
    The arm grows out of the dark corner panel of the window (foot: point on it)"""
    a=np.linspace(0,2*np.pi,m,endpoint=False); w,h,d=size; out=[]; al=.17; tilt=A([[np.cos(al),-np.sin(al),0],[np.sin(al),np.cos(al),0],[0,0,1]]); c,s_=np.cos(a),np.sin(a)
    ring=lambda k,e=0.:np.stack([(.5*w*k-e)*sq(c,.70),0*a,(.5*h*k-e)*sq(s_,.74)*(1-.17*c-.03*np.where(s_<0,c,0))],1)      # from behind; lower at the outer end
    if wedge: ring=lambda k,e=0.:(lambda u,v:np.stack([(.5*w*k-e)*u,0*a,(.5*h*k-e)*v*(1-.24*u)-.10*h*k*np.where(v<0,1-u,0)*.5+.05*h*k*u],1))(sq(c,.50),sq(s_,.50))      # flat top, the lower edge climbing outwards, firm corners
    put=lambda W:(W@tilt.T)+A(at); prof=lambda s:np.sin(.5*np.pi*s)**.72; dep=lambda s:-d*(1-s**2.2)**.60 if s<1 else 0.
    def at_(s): k=max(prof(s),.012); return ring(k)+A([.016*(1-s)**1.5*-1,dep(s),.008*(1-s)])      # the nose sits a little inwards
    pl=.86; f=np.r_[np.linspace(0,pl,n)]; W=[at_(s) for s in f]; e=W[-1]; ctr=e.mean(0); sh=lambda r,w_,dy:r.mean(0)+(r-r.mean(0))*(1-w_/np.linalg.norm(r-r.mean(0),axis=1).mean())+A([0,dy,0]); W+=[sh(e,.0006,.0004),sh(e,.0030,.0006)]; out.append((BODY,closed(put(np.stack(W)),put(A([0,-d*.4,0.])))))
    e2=e+A([0,.0022,0]); W=[sh(e2,.0032,-.0006),sh(e2,.0006,0),e2]+[at_(s)+A([0,.0022*(1-(s-pl)/(1-pl)),0]) for s in np.linspace(pl,1,8)[1:]]
    for k,y in ((.994,.0022),(.982,.0034),(.966,.0032),(.950,.0010),(.944,-.004),(.940,-.012)): W.append(ring(k)+A([0,y,0]))
    out.append((DARK,closed(put(np.stack(W)),put(A([0,-d*.4,0.])))))
    g=[ring(k)*A([1,0,1])+A([0,-.0075-.0022*k*k+(.0006 if k>.92 else 0),0]) for k in (.02,.25,.5,.72,.88,.916,.926)]; X=put(np.stack(g)); k=len(g); I=np.concatenate([np.stack([np.stack([i*m+np.arange(m),i*m+(np.arange(m)+1)%m,(i+1)*m+(np.arange(m)+1)%m],1),np.stack([i*m+np.arange(m),(i+1)*m+(np.arange(m)+1)%m,(i+1)*m+np.arange(m)],1)]).reshape(-1,3) for i in range(k-1)]+[np.stack([np.zeros(m-2,int),np.arange(1,m-1),np.arange(2,m)],1)]); r=np.concatenate(g); N=nm(np.stack([r[:,0]*.36,np.ones(len(r)),r[:,2]*.36],1))@tilt.T; X=X.reshape(-1,3); fn=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]); b=(fn*N[I[:,0]]).sum(1)<0; I[b]=I[b][:,::-1]; out.append((MIRROR,(X,N,I.astype(np.int32))))
    # arm: a broad foot flat on the corner panel, a waist, then into the underside of the shell
    q=S.find([foot],(1,2)); p0,n0=S.at(q)[0],S.nrm0(q)[0]; p1=put(A([-.050,-.046,-.038])); u=np.linspace(0,1,30); mid=p0+n0*np.linalg.norm(p1-p0)*.62-A([0,0,.004]); C=(1-u)[:,None]**2*(p0-n0*.006)+(2*u*(1-u))[:,None]*mid+(u*u)[:,None]*p1; fl=(1-u)**5; ay=.027+.034*fl+.012*u**2; az=.0135+.022*fl-.002*u**2; along=nm(A([0,1.,.06])); T_=nm(np.gradient(C,axis=0)); T_[:3]=n0; e1=nm(along-(T_@along)[:,None]*T_); e2=np.cross(T_,e1)
    W=np.stack([C[i]+np.outer(ay[i]*sq(c,.8),e1[i])+np.outer(az[i]*sq(s_,.8),e2[i]) for i in range(len(u))]); out.append((DARK,closed(W,C.mean(0)))); return out
