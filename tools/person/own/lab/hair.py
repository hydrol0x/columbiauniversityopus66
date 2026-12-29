# hair, caps and scarves: a shell round the head whose outline, seen by the picture's camera, is that of the picture; the picture lies on it where it saw it, the rest is sewn out of its pieces; locks (cards) over it
from rest import *
NA,NT,NL=112,30,40      # round, from crown to the ears, below
CZ=1.668
def project(M,P,N): h=np.concatenate([P,np.ones(P.shape[:-1]+(1,))],-1)@M.T; w=h[...,3]; return np.stack([(h[...,0]/w*.5+.5)*N,(.5-h[...,1]/w*.5)*N,w],-1)
class Shell: pass
def axes(cx,NAz,ntop,nlow,zb):
    """directions of the shell: az 0 ahead, 90 own left; rows: first the crown, then level rows down to zb. -> function(radius grid) -> places"""
    az=np.linspace(-np.pi,np.pi,NAz+1); pol=np.linspace(0,np.pi/2,ntop); z=np.linspace(CZ,zb,nlow+1)[1:]; return az,pol,z
def at(r,cx,az,pol,z):
    a=az[None,:]; top=np.stack([cx+r[:len(pol)]*np.sin(pol)[:,None]*np.cos(a),r[:len(pol)]*np.sin(pol)[:,None]*np.sin(a),CZ+r[:len(pol)]*np.cos(pol)[:,None]],-1); low=np.stack([cx+r[len(pol):]*np.cos(a),r[len(pol):]*np.sin(a),np.broadcast_to(z[:,None],(len(z),len(az)))],-1); return np.concatenate([top,low])
def inner(P,T,cx,az,pol,z):
    """how far the head itself reaches in each direction"""
    r=np.random.default_rng(0); t=P[T]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); n=np.maximum(3,(ar/ar.sum()*160000).astype(int)); i=np.repeat(np.arange(len(T)),n); u,v=r.random(len(i)),r.random(len(i)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; q=t[i,0]*(1-u-v)[:,None]+t[i,1]*u[:,None]+t[i,2]*v[:,None]; q=np.concatenate([q,P[np.unique(T)]]); d=q-[cx,0,CZ]; a=np.arctan2(d[:,1],d[:,0]); top=d[:,2]>=0; rr=np.where(top,np.linalg.norm(d,axis=1),np.hypot(d[:,0],d[:,1])); po=np.arctan2(np.hypot(d[:,0],d[:,1]),d[:,2]); row=np.where(top,po/(np.pi/2)*(len(pol)-1),len(pol)-1+(CZ-q[:,2])/(z[0]-z[1])*1.); ia=np.round((a+np.pi)/(2*np.pi)*(len(az)-1)).astype(int)%(len(az)-1); ir=np.round(row).astype(int); ok=(ir>=0)&(ir<len(pol)+len(z)); R=np.zeros((len(pol)+len(z),len(az)-1)); np.maximum.at(R,(ir[ok],ia[ok]),rr[ok])
    for _ in range(12):
        m=R==0
        if not m.any(): break
        p=np.pad(R,((1,1),(1,1)),mode='wrap'); p[0]=p[1]; p[-1]=p[-2]; s=sum(p[1+a_:p.shape[0]-1+a_,1+b_:p.shape[1]-1+b_] for a_ in (-1,0,1) for b_ in (-1,0,1)); c=sum((p[1+a_:p.shape[0]-1+a_,1+b_:p.shape[1]-1+b_]>0)*1 for a_ in (-1,0,1) for b_ in (-1,0,1)); R=np.where(m&(c>0),s/np.maximum(c,1),R)
    R[0]=R[0].max(); return np.c_[R,R[:,:1]]
def extent(H,ins,M,N,o,d,rmax,r0,thr=.5):
    """how far along o+r*d the hair reaches in the picture; and whether the picture's edge cut it off"""
    r=np.linspace(0,rmax,400); u=project(M,o+r[:,None]*d,N); h=samp(H,u[:,0][None],u[:,1][None])[0]; i=samp(ins,u[:,0][None],u[:,1][None])[0]; on=np.nonzero((h>thr)&(i>.5)&(r>r0-.012))[0]
    if not len(on): return np.nan,False
    # the outermost piece that hangs together with the head
    k=on[0]; gap=0; last=on[0]
    for j in range(on[0],len(r)):
        if h[j]>thr and i[j]>.5: last=j; gap=0
        else: gap+=1
        if gap*(r[1]-r[0])>.040: break
    return r[last],i[min(last+6,len(r)-1)]<.5
def smooth_row(x,s):
    from scipy.ndimage import gaussian_filter1d as g; x=np.array(x,float); m=~np.isnan(x); 
    if not m.any(): return np.zeros_like(x)
    x=np.interp(np.arange(len(x)),np.nonzero(m)[0],x[m]); return g(x,s,mode='nearest')
def cover(s):
    """what is on the head: soft mask of hair (or of the cloth), and which"""
    H=np.clip(np.maximum(s.mask[...,1],np.minimum(s.hair,s.mask[...,1]+.35*s.hair)),0,1)*(1-s.bz*(np.maximum(s.mask[...,1],0)>0)); return H,('cloth' if s.what=='cloth' else 'hair')
def shell(s,log=print):
    N=len(s.im); M,eye=s.M,s.eye; P=s.P; g=G(); ears=g.G['ears']>.5; ext=g.on('skin_exterior'); Te=g.T[ext]; noear=Te[~ears[Te].any(1)]; H,what=cover(s); o=Shell(); o.what=what
    if what=='cloth': H=np.clip(s.mask[...,1]+s.mask[...,4]+s.mask[...,5],0,1)
    o.H=H; m=np.abs(P[:,2]-CZ)<.004; m&=g.G['skin_exterior']>.5; cx=(P[m,0].min()+P[m,0].max())/2; o.cx=cx
    f=np.array([cx,0,CZ])-eye; f/=np.linalg.norm(f); R=np.cross(f,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,f); L_=R      # what the camera has on its right is the own left
    # is an ear covered
    o.ear=[]
    for q in (1,-1):
        e=P[ears&(P[:,1]*q>0)]; e=e[np.abs(e[:,1])>np.percentile(np.abs(e[:,1]),40)]; u=project(M,e,N); o.ear.append(float(samp(H,u[:,0][None],u[:,1][None])[0].mean()))
    # how far down it goes
    zs=np.linspace(CZ,1.38,60); lat=[np.array([np.r_[0,np.abs(P[g.on('skin_exterior',False)&~ears&(np.abs(P[:,2]-z)<.006)&(P[:,1]*q>0)][:,1])].max() for z in zs]) for q in (1,-1)]; lat=[np.minimum(l,.085) for l in lat]; Lx=[[],[]]; cut=[[],[]]
    for iz,z in enumerate(zs):
        for k,q in enumerate((1,-1)): r,c=extent(H,s.ins,M,N,np.array([cx,0,z]),L_*q,.30,lat[k][iz]); Lx[k].append(r); cut[k].append(c)
    Lx=np.array(Lx); cut=np.array(cut); from scipy.signal import medfilt; Lx=np.array([np.where(np.isnan(q),np.nan,medfilt(np.nan_to_num(q),5)) for q in Lx]); Lx[Lx<.03]=np.nan; u=project(M,np.stack([np.full(60,cx),0*zs,zs],1),N); inside=(u[:,1]<N*.999)&(samp(s.ins,np.full((1,60),N/2),u[:,1][None])[0]>.5); o.zlow=zs[inside].min()
    end=[]
    for k in range(2):
        on=~np.isnan(Lx[k])&(Lx[k]>.055); z=CZ
        for j in range(60):
            if on[j]: z=zs[j]
            elif zs[j]<z-.02: break
        end.append(z)
    o.end=end; long_=min(end)<1.585 or np.mean(end)<1.60; cutlow=min(end)<=o.zlow+.012; o.long=long_
    zb=(1.42 if cutlow else min(end)-.012) if long_ else 1.545; o.zb=zb=max(zb,1.40)
    az,pol,z=axes(cx,NA,NT,NL,zb); o.az,o.pol,o.z=az,pol,z; Rin=inner(P,Te if max(o.ear)>.5 else noear,cx,az,pol,z); o.Rin=Rin
    from scipy.ndimage import gaussian_filter
    Rs=gaussian_filter(Rin,(1.2,1.2),mode=('nearest','wrap'))
    # the outline above: in the plane across the look
    psi=np.linspace(-np.pi/2,np.pi/2,61); ro=[]; cu=[]
    dirs=L_*np.sin(psi)[:,None]+U*np.cos(psi)[:,None]; ap=np.arctan2(dirs[:,1],dirs[:,0]); pp=np.arccos(np.clip(dirs[:,2],-1,1)); look=lambda A_,a,p:cv2.remap(A_.astype('f4'),((a+np.pi)/(2*np.pi)*NA).astype('f4')[None],(p/(np.pi/2)*(NT-1)).astype('f4')[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
    rin=look(Rs,ap,pp)
    for a,ri in zip(psi,rin): r,c=extent(H,s.ins,M,N,np.array([cx,0,CZ]),L_*np.sin(a)+U*np.cos(a),.36,ri); ro.append(r); cu.append(c)
    ro,cu=np.array(ro),np.array(cu); th=ro-rin; o.thick_raw=th.copy(); th[cu]+=.010; o.cut=cu; ok=~np.isnan(th)
    if ok.sum()<8: o.kind=s.what if s.what in ('bald','shaved') else 'bald'; o.th=np.zeros(61); o.top=0; return o
    top=np.nanmedian(th[20:41]) if ok[20:41].any() else .02; o.top=top; frac=ok.mean(); o.sides=[np.nanmedian(th[:14]) if ok[:14].any() else 0,np.nanmedian(th[-14:]) if ok[-14:].any() else 0]
    if cu[20:41].mean()>.3: q_=np.nanmedian(np.r_[th[:18],th[-18:]]); v_=np.clip(.8*q_ if q_==q_ else .015,.010,.05); th[cu]=np.clip(th[cu],v_*.8,v_*1.25)      # the picture ends there
    th=np.maximum(smooth_row(th,1.2),.001); o.th=th; o.psi=psi
    o.kind=s.what if s.what in ('bald','shaved') and not long_ else what
    # thickness everywhere
    tL=np.interp(pol,psi[30:],th[30:]); tR=np.interp(pol,-psi[30::-1],th[30::-1]); tt=th[30]; phi=np.arctan2(s.eye[1],s.eye[0]-cx); phi=phi if abs(phi)<1. else 0.; o.phi=phi; azr=az-phi; ca,sa=np.cos(azr),np.sin(azr); front=np.clip(ca,0,1)**2; back=np.clip(-ca,0,1)**2; left=np.clip(sa,0,1)**2; right=np.clip(-sa,0,1)**2
    fr=np.interp(np.degrees(pol),[0,25,50,90],[1,.85,.45,.30])*np.minimum(.5*(tL+tR),tt*1.1)+.002; bk=.92*.5*(tL+tR)+.002; k0=np.interp(np.degrees(pol),[0,30],[0,1]); T1=front*fr[:,None]+back*bk[:,None]+left*tL[:,None]+right*tR[:,None]; T1=T1*k0[:,None]+tt*(1-k0)[:,None]
    # below: the sides from the picture, back and front as an oval through them
    side=[]
    for k in range(2):
        w=np.interp(-z,-zs,np.where(np.isnan(Lx[k]),0,np.nan_to_num(Lx[k]))); w[z<end[k]-.004]=np.nan; side.append(w)
    rows=[]; occ=Rs[NT-1:NT+10,:][:, :].max(0); kb=np.argmin(np.abs(np.abs(az)-np.pi)); backr=Rs[NT-1:, 0]; backmax=np.maximum.accumulate(backr); down=np.clip((CZ-z)/.20,0,1)
    tb=np.clip(np.mean([tL[-1],tR[-1]]),.004,.06); 
    for j in range(len(z)):
        r_in=Rs[NT+j]; sL,sR=[np.nan if np.isnan(side[k][j]) else side[k][j] for k in range(2)]; wr=lambda a:(a+np.pi)%(2*np.pi)-np.pi; iL,iR=np.interp(wr(phi+np.pi/2),az,r_in),np.interp(wr(phi-np.pi/2),az,r_in)
        aL,aR=(max(q,i+.004) if not np.isnan(q) else i+(.004 if not long_ else .012) for q,i in ((sL,iL),(sR,iR))); ab=max(backmax[j]*(1-.16*down[j])+tb*(1-.4*down[j]),r_in[0]+.006) if long_ else r_in[0]+max(.003,tb*A.smooth(1.56,1.64,z[j]))
        af=max(.045,min(.085,np.interp(0,az,r_in)+.004)); c_,s_=np.cos(azr),np.sin(azr); a_=np.where(c_>0,af,ab); b_=np.where(s_>0,aL,aR); e=1/np.sqrt((c_/a_)**2+(s_/b_)**2)
        if not long_: t=np.where(s_>0,max(.0,aL-iL),max(0.,aR-iR)); e=r_in+s_**2*t+(1-s_**2)*np.where(c_<0,ab-r_in[0],.004)
        last=Rs[NT-1]+T1[-1]; f=A.smooth(0,.045,CZ-z[j]); e2=np.maximum(last-Rs[NT-1]+r_in,r_in+.004)*(1-f)+e*f; lat=np.where(s_>0,max(aL,iL+.004)/np.interp(wr(phi+np.pi/2),az,e2),max(aR,iR+.004)/np.interp(wr(phi-np.pi/2),az,e2)); e=e2*(1+s_**2*(lat-1)) if long_ else e; rows.append(np.maximum(e,r_in+.0035))
    r=np.concatenate([Rs[:NT]+T1,np.array(rows)]); r=gaussian_filter(r,(1.0,1.0),mode=('nearest','wrap')); r=np.maximum(r,Rs+.0015); r[:,-1]=r[:,0]; o.r=r; o.P=at(r,cx,az,pol,z); log(s.name,'on the head:',what,o.kind,'top mm %.0f sides %.0f %.0f'%(top*1000,o.sides[0]*1000,o.sides[1]*1000),'down to',np.round(end,3).tolist(),'long' if long_ else 'short','ears covered',np.round(o.ear,2).tolist()); return o
def grid_normals(P):
    dv=np.gradient(P,axis=0); du=np.zeros_like(P); du[:,1:-1]=P[:,2:]-P[:,:-2]; du[:,0]=du[:,-1]=P[:,1]-P[:,-2]; n=np.cross(dv,du); l=np.linalg.norm(n,axis=2,keepdims=True); n=n/np.maximum(l,1e-12); n[0]=[0,0,1]; return n
