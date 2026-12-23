import pickle,sys,cv2,numpy as np,time,os
D='/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/'; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9e4e60d525aee707')
import film; v=film.v; film.size(3840,2160)
Mk=pickle.load(open(D+'masks.pkl','rb')); SC=.5; Vw=[]
for q,(M,m,c) in Mk.items():
    m=cv2.resize(m,None,fx=SC,fy=SC,interpolation=cv2.INTER_AREA)*1; m=(m>0).astype(np.uint8); H,W=m.shape
    ig=np.zeros_like(m)
    if q[:4] in('tour','kid:'):         # the plants hide the foot
        sh=np.zeros_like(m); r=9; sh[r:]=m[:-r]; k=np.ones((1,9),np.uint8); low=np.zeros_like(m); ys=np.nonzero(m.any(1))[0]; low[int(ys[-1]-.22*(ys[-1]-ys[0])):]=1; ig=((cv2.dilate(m,np.ones((2*r+1,5),np.uint8))>0)&(m==0)&(low>0)).astype(np.uint8)
    hol=((cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))>0)&(m==0)).astype(np.uint8); n_,lb_,st_,_=cv2.connectedComponentsWithStats(1-m); hol=np.isin(lb_,[k for k in range(1,n_) if st_[k,4]<400]).astype(np.float32)
    B=v.basis(c[3],c[4],c[6]); f=v.focal(c[5]); s=M[0,0]*SC
    Vw.append(dict(q=q,m=m,ig=ig,di=cv2.distanceTransform(1-m,2,3)*(1+3*hol),do=cv2.distanceTransform(m,2,3),p=np.array(c[:3]),B=B,f=f,s=s,tx=M[0,2]*SC,ty=M[1,2]*SC,n=m.sum(),W=W,H=H))
def rot(a,t):  # rodrigues
    a=a/np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
NA=4
def chain(x,fine=10):
    """returns list of (centre,u,v,d)"""
    p=np.array(x[:3]); az,el,ro,h=x[3:7]; d=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); u=np.cross(d,[0,0,1]); u/=np.linalg.norm(u); w=np.cross(u,d); R=rot(d,ro); u,w=R@u,R@w; S=[(p.copy(),u,w)]; y=x[7:]
    for k in range(NA):
        L,th,r,ph=y[4*k:4*k+4]; p=p+d*max(L,0); S.append((p.copy(),u,w)); n=np.cos(ph)*u+np.sin(ph)*w; ax=np.cross(d,n); r=max(abs(r),h*1.0); N=max(3,int(abs(th)/.16)); c=p+n*r*np.sign(th or 1)
        for i in range(1,N+1): R=rot(ax,th*i/N); S.append((c+R@(p-c),R@u,R@w))
        R=rot(ax,th); p=c+R@(p-c); d,u,w=R@d,R@u,R@w
    p=p+d*max(y[4*NA],0); S.append((p.copy(),u,w)); return S,h
def quads(x):
    S,h=chain(x); C=np.array([[c+h*u+h*w,c-h*u+h*w,c-h*u-h*w,c+h*u-h*w] for c,u,w in S]); return C
def sil(V,C,dx=0,dy=0):
    q=(C.reshape(-1,3)-V['p'])@V['B'].T; q=q[:,:2]/np.maximum(q[:,2:],.05)*V['f']; X=(q[:,0]+1920)*V['s']+V['tx']+dx; Y=(q[:,1]+1080)*V['s']+V['ty']+dy; P=np.stack([X,Y],-1).reshape(-1,4,2); o=np.zeros((V['H'],V['W']),np.uint8)
    P=np.clip(P,-4000,4000); I=np.round(P*16).astype(np.int32)
    for k in range(len(I)-1):
        for j in range(4): cv2.fillConvexPoly(o,cv2.convexHull(np.array([I[k,j],I[k,(j+1)%4],I[k+1,(j+1)%4],I[k+1,j]])),1,shift=4)
    for e in (0,-1): cv2.fillConvexPoly(o,cv2.convexHull(I[e]),1,shift=4)
    return o
def cost(x,full=False,ali=True):
    C=quads(x); r=[]
    for V in Vw:
        o=sil(V,C); 
        if o.sum()<50: r.append(3.); continue
        if ali:
            a=V['m']>0; b=(o>0)&(V['ig']==0); ya,xa=np.nonzero(a); yb,xb=np.nonzero(b)
            if len(xb): lim=5; dx=np.clip(xa.mean()-xb.mean(),-lim,lim); dy=np.clip(ya.mean()-yb.mean(),-lim,lim); o=sil(V,C,dx,dy)
        b=(o>0)&(V['ig']==0); a=V['m']>0; s=np.sqrt(V['n'])
        e=((V['di']*(b&~a)).sum()+(V['do']*(a&~b)).sum())/V['n']/s*30+((b^a).sum())/V['n']; r.append(e if not full else (b^a).sum()/V['n'])
    if full: return r
    x=np.asarray(x); pen=0.; h=x[6]
    for k in range(NA): pen+=.3*max(0,h*1.02-abs(x[7+4*k+2]))+.5*max(0,-x[7+4*k])
    S=C; zmin=S[...,2].min(); pen+=.5*max(0,46.25-zmin)
    return float(np.mean(r))+pen
def cma(f,x0,s0,it,pop=20,seed=0,tm=200):
    rg=np.random.default_rng(seed); n=len(x0); mu=pop//2; w=np.log(mu+.5)-np.log(np.arange(1,mu+1)); w/=w.sum(); me=1/(w**2).sum(); cs=(me+2)/(n+me+5); ds=1+cs+2*max(0,np.sqrt((me-1)/(n+1))-1); cc=(4+me/n)/(n+4+2*me/n); c1=2/((n+1.3)**2+me); cm=min(1-c1,2*(me-2+1/me)/((n+2)**2+me)); C=np.eye(n); m=np.zeros(n); s=1.; ps=pc=np.zeros(n); chi=np.sqrt(n)*(1-1/(4*n)+1/(21*n*n)); best=(1e9,None); t0=time.time(); s0=np.asarray(s0); x0=np.asarray(x0)
    for g in range(it):
        if g%5==0: E,Bm=np.linalg.eigh((C+C.T)/2); E=np.sqrt(np.maximum(E,1e-14))
        z=rg.standard_normal((pop,n)); y=z*E@Bm.T; X=m+s*y; F=np.array([f(x0+s0*t) for t in X]); o=F.argsort()
        if F[o[0]]<best[0]: best=(F[o[0]],x0+s0*X[o[0]])
        yw=w@y[o[:mu]]; m=m+s*yw; ps=(1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(Bm@((Bm.T@yw)/E)); hs=np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*(g+1)))<(1.4+2/(n+1))*chi; pc=(1-cc)*pc+hs*np.sqrt(cc*(2-cc)*me)*yw; C=(1-c1-cm)*C+c1*np.outer(pc,pc)+cm*sum(wi*np.outer(a,a) for wi,a in zip(w,y[o[:mu]])); s*=np.exp(cs/ds*(np.linalg.norm(ps)/chi-1))
        if g%60==0: print(g,round(best[0],4),round(s,4),flush=True)
        if time.time()-t0>tm or s<1e-5: break
    return best
