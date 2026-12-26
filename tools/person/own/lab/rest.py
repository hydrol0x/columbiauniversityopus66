# the head at rest: mouth closed, eyes to the front, the colour of the iris; written in side A's corners
from skin import *; from ship import corners
UP=[13,82,312,81,311,80,310,191,415]; LO=[14,87,317,178,402,88,318,95,324]
def closed(ci,ce,keep=.65,gap=.0004):
    """the likest expression to the picture's with the lips together"""
    m=lm(); low=np.nonzero(m.low)[0]; X=m.v0+np.tensordot(np.r_[ci,ce],np.concatenate([m.Bi,m.Be]),1); g0=(X[UP]-X[LO])[:,1]; op=g0.max()
    if op<.0022: return ce,op
    B=(m.Be[low][:,UP]-m.Be[low][:,LO]); x=ce[low].copy(); x0=x*keep; A_=np.concatenate([B[...,1].T/.0002,B[...,2].T/.0015]); base=(X[UP]-X[LO])-np.tensordot(x,B,1); y=np.r_[(gap-base[:,1])/.0002,(0.0008-base[:,2])/.0015]
    for _ in range(3): x=x0+np.linalg.solve(A_.T@A_+np.eye(len(low))*4,A_.T@(y-A_@x0))
    c=ce.copy(); c[low]=x; return c,op
def gaze(s,V):
    """where the eyes look in the head: up and to the own left, radians, from the two irises"""
    g=G(); old=g.V; g.V=V; o=s.fit; e=o.cam.eye(); out=[]
    for side,k in ((1,473),(-1,468)):
        c,R=A.ball(g,side); u=s.p[k]; d=np.array([(u[0]-o.cam.c[0])/o.cam.f,-(u[1]-o.cam.c[1])/o.cam.f,-1.])@o.cam.R; d/=np.linalg.norm(d); w=e-c; b=(w*d).sum(); q=(w*w).sum()-.0115**2; h=b*b-q; t=-b-np.sqrt(max(h,0)); p=e+t*d-c; out.append([np.arctan2(p[1],p[2]),np.arctan2(p[0],p[2]),np.sqrt(((s.p[[474,475,476,477] if side>0 else [469,470,471,472],:2]-u[:2])**2).sum(1)).mean()*np.linalg.norm(e-c)/o.cam.f])
    g.V=old; return np.array(out)
def turn_eyes(V,yaw,pitch):
    g=G(); V=V.copy()
    for s in (1,-1):
        old=g.V; g.V=V; c,R=A.ball(g,s); g.V=old; m=g.on('left_eye' if s>0 else 'right_eye',False); q=A.nod(V[m]-c,-pitch); ca,sa=np.cos(yaw),np.sin(yaw); V[m]=np.stack([q[:,0]*ca+q[:,2]*sa,q[:,1],-q[:,0]*sa+q[:,2]*ca],1)+c
    return V
def engine(V,nod=None):
    """places in the engine for every corner of the model, the skull as wide as it was seen; nod: how far this head is tipped"""
    g=G(); setup(); import make; old=A.NOD,g.V,A.to_engine.__defaults__
    if nod is not None: A.NOD=nod
    g.V=V; g.__dict__.pop('rim',None); P,W,k,wh=A.join(g,V,make._B); sk=g.G['skin']>.5; y=np.abs(P[:,1]); y0=y+.0032*A.smooth(.045,.076,y+.0032)*A.smooth(1.60,1.655,P[:,2])*sk; P[:,1]=np.sign(P[:,1])*y0; P[(g.G['teeth']>.5)|(g.G['gums']>.5)|(g.G['tongue']>.5),0]-=.0018; piv=np.array([A.to_engine(A.ball(g,q)[0]) for q in (1,-1)])
    la=A.to_engine(A.lashes(g,[V],np.random.default_rng(5))[0][0]); A.NOD=old[0]; g.V=old[1]; return P,piv,la
_n=None
def neutral():
    """side A's face.bin and the same corners out of this program: what is added is only the difference"""
    global _n
    if _n is None:
        g=G(); setup(); g.become(g.V0); g.look={}; so=sys.stdout; sys.stdout=open(os.devnull,'w'); A.wake(g); A.bite(g); sys.stdout=so; V=g.V.copy(); import make; P,W,k,wh=A.join(g,V,make._B); P[(g.G['teeth']>.5)|(g.G['gums']>.5)|(g.G['tongue']>.5),0]-=.0018; la=A.to_engine(A.lashes(g,[V],np.random.default_rng(5))[0][0]); g.become(g.V0); _n=(Bin(FA+'face.bin'),corners(),P,la,V)
    return _n
def bite_only(V):
    g=G(); g.become(V); g.look={}; A.bite(g); V=g.V; g.become(g.V0); return V
def head(s,keep=.65,dn=None):
    """Bin with side A's corners for the person: shape at rest"""
    N,cid,P0,la0,V0=neutral(); o=s.fit; ce,s.open=closed(o.ci,o.ce,keep); D=s.V-shape(o.ci,o.ce); 
    if s.open>.0022: g=G(); mid=lm().v0[[13,14]].mean(0); D=D*(1-.8*np.exp(-(np.linalg.norm((g.V0-mid)*[1,1,.7],axis=1)/.036)**4))[:,None]
    V=D+shape(o.ci,ce); gz=gaze(s,s.V); s.gz=gz; nod=float(np.clip(-gz[:,0].mean(),np.radians(4),np.radians(18))); s.nod=nod; V=bite_only(V); V=turn_eyes(V,0,-nod)
    g=G(); g.V=V; g.__dict__.pop('rim',None)
    for q in (1,-1): g.V=A.clear(g,g.V,q)
    V=g.V; g.V=g.V0; g.__dict__.pop('rim',None); s.Vr=V; P,piv,la=engine(V,nod); s.P=P; b=Bin.__new__(Bin); b.names=N.names; b.look=N.look.copy(); b.look[3:5]=look_of(s); b.look[0]=np.exp(s.t) if hasattr(s,'t') else b.look[0]; b.look[1:3]=getattr(s,'hairtone',b.look[1:3]*.7); b.pivot=piv.astype('f4'); b.r=[]
    for l in range(3):
        v,t,solid,e=N.r[l]; v=v.copy(); i=cid[l]; ok=i>=0; v['p'][ok]+=(P-P0)[i[ok]].astype('f4'); k=v['x'][:,0]; m=k==2
        if m.any(): 
            d=la-la0; 
            if l==0: v['p'][m]+=d.astype('f4')
            else: from scipy.spatial import cKDTree; j=cKDTree(la0).query(N.r[l][0]['p'][m])[1]; v['p'][m]+=d[j].astype('f4')
        m=k==3
        if m.any(): v['p'][m]=P[0]-[.05,0,0]      # brows are in the picture: their cards vanish inside the head
        nn=A.vnormals(v['p'].astype(float),t[:solid]); 
        # corners in one place have one slope
        key=np.round(N.r[l][0]['p']*1e6).astype(np.int64); u,inv=np.unique(np.c_[key,(k==1)*1],axis=0,return_inverse=True); inv=inv.ravel(); f=np.zeros((len(u),3)); p=v['p'].astype(float); fn=np.cross(p[t[:solid,1]]-p[t[:solid,0]],p[t[:solid,2]]-p[t[:solid,0]]); [np.add.at(f,inv[t[:solid,j]],fn) for j in range(3)]; nn=f[inv]; L2=np.linalg.norm(nn,axis=1,keepdims=True); sol=np.isin(k,(0,1,4,5))&(L2[:,0]>0); nn=nn/np.maximum(L2,1e-15); n0=un10(v['n']); nn=np.where(sol[:,None],nn,n0); 
        tt=un10(v['t']); tt=tt-nn*(tt*nn).sum(1,keepdims=True); tt/=np.maximum(np.linalg.norm(tt,axis=1,keepdims=True),1e-9); v['n']=A.packn(nn); v['t']=A.packn(tt); b.r.append((v,t,solid,e))
    return b
def cam_e(s,size):
    """the picture's camera for the head in the engine: 4x4, eye"""
    o=s.fit; old=A.NOD; A.NOD=s.nod; E=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1.]]); q=A.to_engine(E); A.NOD=old; M=np.eye(4); M[:3,3]=q[0]; M[:3,0]=q[1]-q[0]; M[:3,1]=q[2]-q[0]; M[:3,2]=q[3]-q[0]; e2m=np.linalg.inv(M); V4=np.eye(4); V4[:3,:3]=o.cam.R; V4[:3,3]=o.cam.t; N=len(s.im); n,f=.05,20.; K=np.array([[2*o.cam.f/N,0,-(2*o.cam.c[0]/N-1),0],[0,2*o.cam.f/N,-(1-2*o.cam.c[1]/N),0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]]); return K@V4@e2m,(M@np.r_[o.cam.eye(),1])[:3]
def iris(s):
    """linear colour of the iris at the rim and round the pupil, as seen"""
    N=len(s.im); In=lin(s.im/255.); yy,xx=np.mgrid[:N,:N]; r1,r0=[],[]
    for c,ring,lid in ((468,[469,470,471,472],[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]),(473,[474,475,476,477],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466])):
        u=s.p[c,:2]; r=np.linalg.norm(s.p[ring,:2]-u,axis=1).mean(); m=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(m,cv2.convexHull(s.p[lid,:2].astype('f4')).astype(int),1); m=cv2.erode(m,np.ones((3,3)),iterations=max(1,int(r*.12))); d=np.hypot(xx+.5-u[0],yy+.5-u[1])/r; low=yy+.5>u[1]-.45*r
        for a,b,o in ((.62,.88,r1),(.38,.6,r0)):
            q=In[(d>a)&(d<b)&(m>0)&low]
            if len(q)>12: Lq=q.mean(1); o.append(np.median(q[Lq<np.percentile(Lq,80)],0))
    return np.mean(r1,0) if r1 else None,np.mean(r0,0) if r0 else None
_im=None
def look_of(s):
    """skin, hair, brows, iris at the rim and round the pupil, as side A's files have them"""
    global _im
    if _im is None: f=cv2.imread(FA+'fine_0eye_n.jpg')[...,2]/255.; n=len(f); yy,xx=np.mgrid[:n,:n]; r=np.hypot(xx+.5-n/2,yy+.5-n/2)/n*28; m=(r>2.6)&(r<5.); _im=float((f[m]**2*1.05+.05).mean()*1.25)
    a,b=iris(s); k=np.exp(getattr(s,'gain',np.zeros(3))); a=None if a is None else a*k; b=None if b is None else b*k; d=np.array([[.03,.018,.012],[.05,.03,.02]])
    if getattr(s,'white',None) is not None and s.white[1]>200 and a is not None and b is not None:      # against the white beside it: its shade and the light's colour go
        w=np.maximum(s.white[0],1e-3); wn=w/w[1]; cast=np.where((wn>.55)&(wn<1.45),wn,1.); f=np.clip(.34/w[1],.8,4.5)**.75; a,b=[np.maximum(x/k/cast**.8*f,.004) for x in (a,b)]
    q_=0; q=np.stack([d[0] if a is None else a*.95,d[1] if b is None else b*1.15])/_im; q=np.clip(q,.008,.5); return q
