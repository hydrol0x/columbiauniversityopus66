# the picture laid out on the head: crop, masks, fit, free warp, colour without its light, what is not seen filled in
from fit import *; from skinbase import *
import glob
def photo(name):
    f=(sorted(glob.glob(L+'../test/%s*.jpg'%name))+sorted(glob.glob(L+'pics/%s_front.png'%name)))[0]; return cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB)
def frame(a,big=1280):
    """the head with hair and shoulders, square, at most big; parts outside the picture: mask 0"""
    k=min(1,1024/max(a.shape)); q=see.points(cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else a)
    if q is None: return None
    p=q[0][:468,:2]/k; c=(p.min(0)+p.max(0))/2; r=(p.max(0)-p.min(0)).max()*1.35; x0,y0=c-[r,r*1.08]; n=int(round(2*r)); s=min(1.6,big/n) if n<big else big/n; N=int(round(n*s)); M=np.array([[s,0,-x0*s],[0,s,-y0*s]]); b=a
    if s<.75: b=cv2.GaussianBlur(a,(0,0),.45/s)
    im=cv2.warpAffine(b,M,(N,N),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); ins=cv2.warpAffine(np.ones(a.shape[:2],'f4'),M,(N,N),flags=cv2.INTER_LINEAR); return im,ins,s
def guided(I,p,r,eps):
    f=lambda x:cv2.blur(x,(r,r)); I=I.astype('f4'); p=p.astype('f4'); mI,mp_=f(I),f(p); a=(f(I*p)-mI*mp_)/(f(I*I)-mI*mI+eps); b=mp_-a*mI; return f(a)*I+f(b)
def segments(im,p):
    """background, hair, body, face, clothes, others at the size of the picture: the net sees the head alone and the whole frame, and the edges are drawn to those of the picture"""
    N=len(im); m,h=see.masks(im); lo,hi=p[:,:2].min(0),p[:,:2].max(0); r=(hi-lo).max()*.85; c=(lo+hi)/2-[0,.12*r]; x0,y0=np.maximum(0,(c-r).astype(int)); x1,y1=np.minimum(N,(c+r).astype(int)); m2,h2=see.masks(im[y0:y1,x0:x1]); w=np.zeros((N,N),'f4'); w[y0:y1,x0:x1]=1; e=int(r*.08); w=cv2.blur(cv2.erode(w,np.ones((2*e+1,)*2),borderValue=1),(2*e+1,)*2)[...,None]; full=np.zeros_like(m); full[y0:y1,x0:x1]=m2; m=m*(1-w)+full*w; hh=np.zeros_like(h); hh[y0:y1,x0:x1]=h2; h=h*(1-w[...,0])+hh*w[...,0]
    L_=cv2.cvtColor(im,cv2.COLOR_RGB2LAB).astype('f4')/255; r=max(3,int(N*.012)); o=[np.mean([guided(L_[...,j],m[...,k],r,1e-4) for j in range(3)],0) for k in range(6)]; m=np.clip(np.stack(o,-1),0,1); m/=np.maximum(m.sum(-1,keepdims=True),1e-3); return m.astype('f4'),np.clip(np.mean([guided(L_[...,j],h,r,1e-4) for j in range(3)],0),0,1)
def hat(d,s): return np.exp(-d**2/(2*s*s))
def warp_free(V,o,p,sm=(.018,.006),lam=(.6,.35)):
    """what the model cannot say: the corners go along the picture's plane until the 468 lie where they were seen"""
    m=lm(); g=G(); V=V.copy(); D=np.zeros_like(V)
    sk=np.nonzero(g.G['skin']>.5)[0]; done=np.zeros((468,2))
    for s,l in zip(sm,lam):
        X=np.einsum('nkj,nk->nj',(V+D)[m.t],m.b)[:468]; u=o.cam(X); d=np.stack([(p[:468,0]-u[:,0])/o.cam.f*u[:,2],-(p[:468,1]-u[:,1])/o.cam.f*u[:,2]],1); K=hat(np.linalg.norm(X[:,None]-X[None],axis=2),s); w=np.linalg.solve(K+l*np.eye(468),d); Kv=hat(np.linalg.norm((V+D)[sk][:,None]-X[None],axis=2),s); D[sk]+=np.c_[Kv@w,np.zeros(len(sk))]@o.cam.R
    return V+D
VZ='''#version 330
in vec3 p; uniform vec4 K; uniform vec3 C; out float z; void main(){ z=-p.z; float n=.05,f=20.; gl_Position=vec4(K.x*p.x+K.z*z,K.y*p.y+K.w*z,(z*(f+n)-2.*f*n)/(f-n),z); }'''
FZ='''#version 330
in float z; out vec4 o; void main(){ o=vec4(z,0.,0.,1.); }'''
_pz=None
def depth(V,T,cam,N):
    """distance from the camera for each pixel of the frame"""
    global _pz
    c=ctx(); 
    if _pz is None: _pz=c.program(vertex_shader=VZ,fragment_shader=FZ)
    Y=(V@cam.R.T+cam.t).astype('f4'); vb=c.buffer(Y.tobytes()); ib=c.buffer(T.astype('u4').tobytes()); va=c.vertex_array(_pz,[(vb,'3f','p')],ib); _pz['K'].value=(2*cam.f/N,2*cam.f/N,2*cam.c[0]/N-1,1-2*cam.c[1]/N); ct=c.renderbuffer((N,N),4,dtype='f4'); dr=c.depth_renderbuffer((N,N)); fb=c.framebuffer([ct],dr); fb.use(); fb.clear(99,0,0,0,depth=1.); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE); va.render(); a=np.frombuffer(fb.read(components=4,dtype='f4'),'f4').reshape(N,N,4)[::-1,:,0].copy()
    for q in (va,vb,ib,fb,ct,dr): q.release()
    return a
def sh(n): x,y,z=n[...,0],n[...,1],n[...,2]; return np.stack([np.ones_like(x),x,y,z,x*y,y*z,3*z*z-1,x*z,x*x-y*y],-1)
def samp(im,u,v,interp=cv2.INTER_LINEAR): return cv2.remap(im,(u-.5).astype('f4'),(v-.5).astype('f4'),interp,borderMode=cv2.BORDER_REPLICATE)
INNER=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
class Person: pass
def begin(name,a=None):
    f=L+'w/p_%s.pkl'%name
    if a is None: a=photo(name)
    s=Person(); s.name=name; r=frame(a); 
    if r is None: return None
    s.im,s.ins,s.scale=r; N=len(s.im); q=see.points(s.im); s.p,s.blend,_=q; s.mask,s.hair=segments(s.im,s.p); s.fit=solve(s.p,(N,N),sig=.004 if noise() is None else None); return s
LOC=np.log(np.array([[.261,.149,.084],[.421,.265,.172],[.095,.05,.029],[.201,.108,.061],[.362,.222,.138],[.465,.299,.219]]))
def balance(t,free=.13,rest=.18):
    """colours of skins lie on a line; what the picture's light adds beyond how people differ is taken out. t: log of the tone -> what to add to all logs"""
    x=LOC.mean(1); A_=np.c_[x,np.ones(6)]; k1=np.linalg.lstsq(A_,LOC[:,0]-LOC[:,1],rcond=None)[0]; k2=np.linalg.lstsq(A_,LOC[:,1]-LOC[:,2],rcond=None)[0]; m=np.clip(t.mean(),-3.6,-1.); f=lambda d:np.sign(d)*min(abs(d),free+rest*max(0,abs(d)-free)); a=k1@[m,1]; b=k2@[m,1]; rg=a+f(t[0]-t[1]-a); gb=b+f(t[1]-t[2]-b); n=np.array([rg,0,-gb]); w=np.array([.25,.65,.10]); return n+(w*(t-n)).sum()-t
def whites(s):
    """the white of the eyes, linear, where it can be seen well: the least coloured of the bright places beside the iris; and how surely it is white (its own colour against the skin's)"""
    N=len(s.im); In=lin(s.im/255.); yy,xx=np.mgrid[:N,:N]; q=[]
    for c,ring,lid in ((468,[469,470,471,472],[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]),(473,[474,475,476,477],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466])):
        u=s.p[c,:2]; r=np.linalg.norm(s.p[ring,:2]-u,axis=1).mean(); m=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(m,cv2.convexHull(s.p[lid,:2].astype('f4')).astype(int),1); m=cv2.erode(m,np.ones((3,3)),iterations=max(1,int(r*.16))); d=np.hypot(xx+.5-u[0],yy+.5-u[1])/r; q.append(In[(d>1.15)&(d<2.6)&(m>0)])
    q=np.concatenate(q)
    if len(q)<20: return None,0
    l=q.mean(1); sat=np.log(np.maximum(q[:,0],1e-3)/np.maximum(q[:,1],1e-3)); k=(l>np.percentile(l,40))&(l<np.percentile(l,95)); k&=sat<=np.percentile(sat[k],50); return np.median(q[k],0),len(q)
def exposure(s):
    """a face in the dark: log of what to add. Only where the picture as a whole is dark and the whites of the eyes are too; a third of what they say, for lids shade them"""
    w,c=whites(s); md=float(np.median(lin(s.im/255.)[s.ins>.9])); s.white=None if w is None else (w,c)
    if w is None or c<250 or w[0]/max(w[1],1e-4)>1.32: return 0.
    return float(np.clip(-np.log(w[1]/.33)*.36,0,.75)*A.smooth(.10,.04,md))
def hairgain(s,gain,In):
    """hair is never green or blue by itself: how much of a cast the skin shows is found in the hair too"""
    m=s.mask[...,1]*(1-s.bz)>.95; 
    if m.sum()<800: return gain,1.
    h=np.log(np.maximum(np.median(In[m],0),1e-4)); bad=lambda q:max(0,.03-(q[0]-q[1]))+max(0,.0-(q[1]-q[2]))+max(0,(q[1]-q[2])-1.3); a=np.linspace(0,1,21); c=np.array([bad(h+x*gain) for x in a]); al_=a[np.nonzero(c<=c.min()+.02)[0].max()]; return gain*al_,al_
def colour(s,size=1024,beta=.85,sym=.7,even=.35,log=print):
    g=G(); N=len(s.im); o=s.fit; s.V=warp_free(shape(o.ci,o.ce),o,s.p); from skull import skull; skull(s,log); V=s.V; Tsk=g.T[g.on('skin')]; z=depth(V,Tsk,o.cam,N); s.z=z
    X,on=places(V,size); nv=A.vnormals(V,g.T); n,_=places(nv,size); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6); u=o.cam(X.reshape(-1,3)).reshape(X.shape); u[~on]=[0,0,1]; e=o.cam.eye()-X; cs=(e*n).sum(2)/np.maximum(np.linalg.norm(e,axis=2),1e-6)
    zz=samp(z,u[...,0],u[...,1]); seen=on&(u[...,2]<zz+.0035)&(cs>.05); In=lin(s.im/255.); 
    # which pixels are skin
    m=s.mask; from skull import beard_zone; bz=s.bz; dz=cv2.dilate(z,np.ones((3,3)))-cv2.erode(np.where(z>9,0,z),np.ones((3,3))); rr=max(2,int(np.ptp(s.p[:468,0])*.010)); jump=cv2.dilate((dz>.010).astype('f4'),np.ones((2*rr+1,)*2)); jump=cv2.GaussianBlur(jump,(0,0),rr*.6); sk=np.clip(m[...,3]+m[...,2]+m[...,1]*bz-.5*m[...,1]*(1-bz),0,1); sk=np.minimum(sk,1-np.clip(s.hair*1.2-.15,0,1)*(1-np.maximum(smooth_brow(s,N),bz))) if s.what not in ('bald','shaved') else np.clip(m[...,3]+m[...,2]+m[...,1],0,1); rr=max(3,int(np.ptp(s.p[:468,0])*.022)); sk=cv2.erode(sk.astype('f4'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*rr+1,)*2)); sk=cv2.GaussianBlur(sk,(0,0),rr*.5); mo=np.zeros((N,N),np.uint8); q=s.p[INNER,:2]; gap=np.linalg.norm(s.p[13,:2]-s.p[14,:2])/np.ptp(s.p[:468,0]); s.gap=gap
    if gap>.012: cv2.fillPoly(mo,[np.round(q*16).astype(int)],1,cv2.LINE_8,4); d=max(1,int(np.ptp(s.p[:468,0])*.012)); mo=cv2.dilate(mo,np.ones((2*d+1,)*2)); sk=np.minimum(sk,1-cv2.GaussianBlur(mo.astype('f4'),(0,0),d*.5))
    s.sk=sk; k=samp((sk*(1-jump)).astype('f4'),u[...,0],u[...,1])*samp(s.ins,u[...,0],u[...,1])
    c=np.stack([samp(In[...,j],u[...,0],u[...,1],cv2.INTER_CUBIC) for j in range(3)],-1); c=np.maximum(c,1e-4); a0,tones,pore,nrm,thin=make(size)
    ear=region('ears',size); inside=np.clip(region('eye_sockets',size)+region('mouth_sock',size),0,1); neck=np.maximum(region(A.smooth(.212,.198,g.V0[:,1]+.42*(g.V0[:,2]-.0176)),size),A.smooth(-.45,-.8,(n@o.cam.R.T)[...,1])*(X[...,1]<.235))
    w=seen*A.smooth(.34,.62,cs)*A.smooth(.55,.9,k)*(1-A.smooth(.2,.7,ear))*(1-A.smooth(.05,.4,inside))*(1-neck); w=w.astype('f4')
    # strands that hang into the forehead are not skin
    lm_=np.log(c.mean(2)).astype('f4'); fore=region(A.smooth(.327,.336,g.V0[:,1])*(g.V0[:,2]>.02),size); mb=cv2.GaussianBlur(lm_*w,(0,0),size*.045)/np.maximum(cv2.GaussianBlur(w,(0,0),size*.045),1e-3); dark=((mb-lm_>.22)&(fore>.5)).astype(np.uint8); k_=np.ones((5,5),np.uint8); dark=cv2.dilate(cv2.morphologyEx(dark,cv2.MORPH_OPEN,k_),np.ones((19,19),np.uint8)); w=w*(1-cv2.GaussianBlur(dark.astype('f4'),(0,0),3)*(s.what not in ('bald','shaved')))
    w=np.minimum(w,cv2.GaussianBlur(cv2.erode(w,np.ones((3,3))),(0,0),1.5*size/1024)*1.0); s.w=w; from beard import beardness; beardness(s); bU=samp(np.maximum(s.mask[...,1]*bz,s.B*(.95 if s.hang>.12 else .7)).astype('f4'),u[...,0],u[...,1]); bU=cv2.GaussianBlur(bU,(0,0),2); s.bU=bU; bU=np.maximum(bU,samp((s.mask[...,1]*(1-smooth_brow(s,N))).astype('f4'),u[...,0],u[...,1])) if s.what in ('bald','shaved') else bU
    # light: spherical harmonics, one tone for the skin
    lc=np.log(c); r=lc-a0; ok=(w>.6)&(bU<.25)&(region('upper_lip',size)+region('lower_lip',size)<.1); nc=n@o.cam.R.T; H=sh(nc); q=np.nonzero(ok.ravel())[0][::7]; h=H.reshape(-1,9)[q]; y=r.reshape(-1,3)[q]; ww=w.ravel()[q]; reg=np.diag([1e-6,1,1,1,3,3,3,3,3])*len(q)*.012; C=np.zeros((9,3)); 
    for it in range(8):
        e_=y-h@C; d=np.abs(e_-np.median(e_,0)).mean(1); rb=ww/np.maximum(d,.06); lows=np.where(e_.mean(1)<-.25,.3,1.); W=(rb*lows)[:,None]; C=np.linalg.solve(h.T@(h*W)*1.0+reg*W.mean(),h.T@(y*W))
    s.light=C; S=H@C-C[0]; S=S-np.median(S.reshape(-1,3)[q],0); S=np.clip(S,-.9,.9); l=lc-beta*S; log('light',np.round(C[:4],2).tolist())
    # shadows: the two halves alike in the large
    mu,mv=(None,None); sig=size*.035; fl=lambda x:x[:,::-1]; blur=lambda x,w_:cv2.GaussianBlur(x*w_[...,None],(0,0),sig)/np.maximum(cv2.GaussianBlur(w_,(0,0),sig),1e-3)[...,None]; wB=w*(1-A.smooth(.15,.5,bU)); lw=blur(l,wB); wf=np.minimum(cv2.GaussianBlur(w,(0,0),sig),fl(cv2.GaussianBlur(w,(0,0),sig))); D=lw-fl(lw); l=l-.5*sym*D*A.smooth(.1,.5,wf)[...,None]; w2=np.maximum(w,fl(w)*.0)
    # and not far from how a face is coloured
    t=np.median((l-a0)[ok],0); lw=blur(l-a0,wB)-t; bw=A.smooth(.1,.5,cv2.GaussianBlur(w,(0,0),sig)); mid=np.exp(-(X[...,0]/.045)**2)[...,None]; ev=even+(.85-even)*(1-mid)*(lw.mean(-1,keepdims=True)<0); edge=A.smooth(.35,.92,cv2.GaussianBlur(w,(0,0),size*.03))[...,None]; ev=1-(1-ev)*edge; gr=lw.mean(-1,keepdims=True); l=l-(ev*gr+np.maximum(ev,.75)*(lw-gr))*bw[...,None]; t=np.median((l-a0)[ok],0); s2=size*.014; b2=lambda x,w_:cv2.GaussianBlur(x*w_[...,None],(0,0),s2)/np.maximum(cv2.GaussianBlur(w_,(0,0),s2),1e-3)[...,None]; l=l-(1-edge)*np.minimum(b2(l-a0,wB)-t,.25)*bw[...,None]*(1-A.smooth(.15,.5,bU))[...,None]; s.tone_seen=np.exp(t)
    # the other half where only that is seen
    lf,wf=fl(l),fl(w); both=np.maximum(w,wf); mir=np.where((w>.5)[...,None],l,0); r=l-a0; rf=lf-a0; tot=w+wf*(1-w)*.9; R=(r*w[...,None]+rf*(wf*(1-w)*.9)[...,None])/np.maximum(tot,1e-4)[...,None]; base=push(R.astype('f4'),np.where(tot>.85,tot,0).astype('f4')); far=cv2.GaussianBlur(tot,(0,0),size*.05); base=base*A.smooth(0,.25,far)[...,None]+t*(1-A.smooth(0,.25,far))[...,None]; base=cv2.GaussianBlur(base,(0,0),size*.012)
    out=R*tot[...,None]+base*(1-tot)[...,None]+a0; out=out+pore*(1-tot)[...,None]*.8; s.gain=balance(t); s.hgain,al_=hairgain(s,s.gain,In); s.expo=exposure(s); s.gain=s.gain*(.45+.55*al_)+s.expo; s.hgain=s.hgain+.45*s.expo; out=out+s.gain; t=t+s.gain; s.l=out; s.t=t; s.lraw=lc+s.gain; s.seenU=seen; s.hU=np.where(cs>.25,samp(np.maximum(s.mask[...,1],s.hair*.6),u[...,0],u[...,1]),0)*on; s.csU=cs; s.a0=a0; s.nrm=nrm; s.thin=thin; s.tot=tot; s.on=on; return s
def smooth_brow(s,N):
    """1 about the brows: what the hair net takes for hair there is skin with its brows on it"""
    B=[[70,63,105,66,107,55,65,52,53,46],[300,293,334,296,336,285,295,282,283,276]]; m=np.zeros((N,N),np.uint8)
    for b in B: cv2.fillConvexPoly(m,cv2.convexHull(s.p[b,:2].astype('f4')).astype(int),255)
    r=int(np.ptp(s.p[:468,0])*.05)|1; m=cv2.dilate(m,np.ones((r,r))); return cv2.GaussianBlur(m,(0,0),r*.3)/255.
def tone(s):
    """how bright the skin is by itself: the picture's own, held within what skins are"""
    return s.tone_seen
KEEP=('name','im','scale','p','blend','fit','V','tone_seen')
def put(s):
    d={k:s.__dict__[k] for k in ('name','im','scale','p','blend','fit')}; f=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8); d['m8']=(f(s.ins),f(s.mask),f(s.hair)); np.savez_compressed(L+'w/p_%s.npz'%s.name,d=np.frombuffer(pickle.dumps(d),np.uint8))
def get(n,again=False):
    f=L+'w/p_%s.npz'%n
    if again or not os.path.exists(f):
        s=begin(n); 
        if s is not None: put(s)
        return s
    d=pickle.loads(np.load(f)['d'].tobytes()); s=Person(); s.__dict__.update(d); s.ins,s.mask,s.hair=[q.astype('f4')/255 for q in d['m8']]; return s
