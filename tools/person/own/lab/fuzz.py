# beards that stand out or hang: a shell before chin and jaw with the picture on it and locks over it. Glasses: the frame cut out of the picture, with an edge, and bars to the ears
from lock import *; from beard import *
def beard(s,log=print):
    B=s.B; N=len(s.im); w=np.ptp(s.p[:468,0]); P2=s.p[:,:2]; z_=np.zeros((N,N),np.uint8); cv2.fillConvexPoly(z_,cv2.convexHull(P2[[165,167,164,393,391,0,37,267,92,322]].astype('f4')).astype(int),1); mou=float(B[z_>0].mean()); area=float(B.sum()/w**2); yaw=abs(np.arctan2(s.eye[1],s.eye[0])); full=s.hang>.12 and area>.25 and yaw<.35; big=mou>.6 and area>.13; s.mou=mou
    if not (full or big): return None
    g=G(); P=s.P; tm=lm().t; pt=lambda k:np.einsum('kj,k->j',P[tm[k]],lm().b[k]); chin,nose,lip=pt(152),pt(2),pt(0); xb=chin[0]-.070; o=Shell(); o.what='beard'; o.long=True; o.cx=xb; nr=30; zt=nose[2]+.004; uu=project(s.M,np.stack([np.full(80,chin[0]),0*np.zeros(80),np.linspace(chin[2]+.02,chin[2]-.22,80)],1),N); f=(s.mask[...,3]+s.mask[...,1])*s.bz; v=samp(f.astype('f4'),uu[:,0][None],uu[:,1][None])[0]; k=np.nonzero(v<.5)[0]; zb=np.linspace(chin[2]+.02,chin[2]-.22,80)[k[0]] if len(k) and full else chin[2]-.012; zb=min(zb,chin[2]-.010)-.004; z=np.linspace(zt,zb,nr); az=np.linspace(-np.radians(115),np.radians(115),NA+1); ext=g.on('skin_exterior'); Te=g.T[ext]; Te=Te[~(g.G['ears'][Te]>.5).any(1)]
    q=P[Te]; c=np.concatenate([q[:,0],q[:,1],q[:,2],(q[:,0]+q[:,1])/2,(q[:,1]+q[:,2])/2,(q[:,0]+q[:,2])/2,q.mean(1)]); a=np.arctan2(c[:,1],c[:,0]-xb); r=np.hypot(c[:,0]-xb,c[:,1]); ia=np.round((a-az[0])/(az[1]-az[0])).astype(int); iz=np.round((zt-c[:,2])/(z[0]-z[1])).astype(int); ok=(ia>=0)&(ia<=NA)&(iz>=0)&(iz<nr); R=np.zeros((nr,NA+1)); np.maximum.at(R,(iz[ok],ia[ok]),r[ok]); from scipy.ndimage import maximum_filter,gaussian_filter; R2=maximum_filter(R,(1,5)); R=np.where(R>0,R,R2); R=np.where(R>0,R,.03); R=gaussian_filter(R,(.7,1.5),mode='nearest')
    f_=np.array([xb,0,0])-s.eye*[1,1,0]; f_/=np.linalg.norm(f_); side=np.array([-f_[1],f_[0],0]) ; side=side if side[1]>0 else -side; Y=[[],[]]
    for zz in z:
        for k_,q_ in enumerate((1,-1)): rr=np.linspace(.0,.13,200); u=project(s.M,np.array([xb+.03,0,zz])+rr[:,None]*side*q_,N); h=samp(f.astype('f4'),u[:,0][None],u[:,1][None])[0]; on=np.nonzero(h>.5)[0]; Y[k_].append(rr[on[-1]] if len(on) else np.nan)
    Y=[smooth_row(np.array(y),1.) for y in Y]; depth=np.clip((chin[2]+.006-z)/.02,0,1)[:,None]; T0=(.003+.007*np.clip(s.hang/.3,0,1)) if full else .003; T=T0*np.clip((zt-z)/.03,0.25,1)[:,None]*np.ones_like(R); T+=((.004 if full else .008)*np.exp(-((z-(lip[2]+nose[2])/2)/.012)**2)[:,None]*np.exp(-(az/np.radians(38))**2)[None]) if big else 0
    down=np.clip((chin[2]-z)/max(.03,chin[2]-zb),0,1)[:,None]; af=(chin[0]+.012-xb)*(1-.28*down**1.5); c_,s_=np.cos(az),np.sin(az); b_=np.where(s_>0,np.array(Y[0])[:,None],np.array(Y[1])[:,None]); b_=np.maximum(b_,.02); e=1/np.sqrt((np.maximum(c_,1e-3)/af)**2+(s_/b_)**2); r=np.maximum(R+T,0)*(1-depth)+np.maximum(e,R*(1-depth)+.0)*depth if full else R+T; r=gaussian_filter(r,(.8,1.),mode='nearest'); o.r=r; o.P=np.stack([xb+r*c_,r*s_,np.broadcast_to(z[:,None],r.shape)],-1); inn=np.where(depth>0,np.minimum(r-.004,R),R); o.Pin=np.stack([xb+inn*c_,inn*s_,np.broadcast_to(z[:,None],r.shape)],-1); o.zb=zb; o.end=[zb,zb]; o.top=.03
    keep=o.P; o.P=o.Pin; o.TPin=lay(o,s)[0]; o.P=keep; TP,n=lay(o,s); In=(lin(s.im/255.)*np.exp(s.hgain)).astype('f4'); u=project(s.M,TP,N); v=s.eye-TP; cs=((v*n).sum(-1)/np.linalg.norm(v,axis=-1)).astype('f4'); Bz=np.maximum(B,(f*(np.arange(N)[:,None]>P2[152,1]))*(1. if full else 0)); al=samp(Bz.astype('f4'),u[...,0],u[...,1]); al=al*A.smooth(.05,.25,cs); al[:int(TH*.02)]=0; azT=np.arctan2(TP[...,1],TP[...,0]-xb); al=al*(1. if full else A.smooth(lip[2]-.030,lip[2]-.018,TP[...,2])*A.smooth(np.radians(50),np.radians(38),np.abs(azT))); col=np.stack([samp(In[...,j],u[...,0],u[...,1]) for j in range(3)],-1); m=((al>.85)&(cs>.3)).astype('f4'); l=np.log(np.maximum(col,3e-4)); m=cv2.erode(m,np.ones((9,9))); Lp=push((l*1.).astype('f4'),m); k_=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2)[...,None]; o.col=np.exp(l*k_+Lp*(1-k_)); o.alpha=al.astype('f4'); o.mean=np.exp(np.median(l[m>0],0)); lum=np.log(np.maximum(o.col.mean(2),1e-4)).astype('f4'); o.coh,o.J=kind_of(lum,m>0,.0004); o.coh=.75; o.TP=TP; o.Tn=n; o.sc=al; o.cards=locks(s,o,np.random.default_rng(9),count=420 if full else 160,Lmax=.05 if full else .022,wmul=.7,every=True); log(s.name,'beard:','full' if full else 'moustache','moustache %.2f area %.2f hang %.2f'%(mou,area,s.hang),'from %.3f to %.3f'%(zt,zb)); return o
VG='''#version 330
in vec3 p,n; in vec2 u; in float k; uniform mat4 M; out vec3 P,N; out vec2 U; out float K; void main(){ P=p; N=n; U=u; K=k; gl_Position=M*vec4(p,1.); }'''
FG='''#version 330
in vec3 P,N; in vec2 U; in float K; uniform sampler2D C; uniform int mode; uniform vec3 eye,Ld,Lc,sky,ground,fill,Fd; out vec4 o; void main(){ vec4 c=texture(C,U); if(K<.5&&c.a<.5) discard; if(mode==2){ o=vec4(1); return; } vec3 n=normalize(N),v=normalize(eye-P); if(dot(n,v)<0.) n=-n; vec3 a=pow(c.rgb,vec3(2.2)); if(K>.5) a*=.9; vec3 r=a*(mix(ground,sky,n.z*.5+.5)+fill*max(dot(n,Fd)*.6+.4,0.)+Lc*max(dot(n,Ld),0.)); vec3 h=normalize(v+Ld); r+=(.04+.4*pow(1.-max(dot(n,v),0.),5.))*(Lc*pow(max(dot(n,h),0.),60.)*3.+mix(ground,sky,clamp(reflect(-v,n).z*.7+.5,0.,1.))*.5); o=vec4(r,1.); }'''
_pg=None
class Frame:
    def __init__(s,d,t,tx):
        global _pg
        c=ctx()
        if _pg is None: _pg=c.program(vertex_shader=VG,fragment_shader=FG)
        s.d,s.t,s.tx=d.astype('f4'),t.astype('u4'),tx; s.vb=c.buffer(s.d.tobytes()); s.ib=c.buffer(s.t.tobytes()); s.C=tex(tx); s.va=c.vertex_array(_pg,[(s.vb,'3f 3f 2f 1f','p','n','u','k')],s.ib,skip_errors=True); s.tris=len(t)
    def shadow(s,lm): s.C.use(10); setu(_pg,'C',10); setu(_pg,'M',lm.T); setu(_pg,'mode',2); s.va.render()
    def draw(s,M,eye,l,Ld,lm,tt):
        s.C.use(10)
        for k,v in dict(M=M.T,eye=eye,Ld=Ld,Lc=np.array(l['Lc']),sky=np.array(l['sky']),ground=np.array(l['ground']),fill=np.array(l['fill']),Fd=np.array(l['Fd'],float)/np.linalg.norm(l['Fd']),C=10,mode=0).items(): setu(_pg,k,v)
        s.va.render()
    def free(s): [q.release() for q in (s.va,s.vb,s.ib,s.C)]
def glasses(s,log=print):
    """-> corners, triangles, picture of the frame; None without glasses"""
    N=len(s.im); w=np.ptp(s.p[:468,0]); P2=s.p[:,:2]; m=s.mask[...,5]; el,er=P2[[362,263]].mean(0),P2[[33,133]].mean(0); mid=(el+er)/2; e=np.linalg.norm(el-er); ax=(el-er)/e; nx=np.array([-ax[1],ax[0]]); yy,xx=np.mgrid[:N,:N]; q=np.stack([xx+.5-mid[0],yy+.5-mid[1]],-1); a,b=q@ax/e,q@nx/e; zone=(np.abs(a)<1.35)&(np.abs(b)<.62); G_=np.where(zone,m,0).astype('f4'); lay_=[]
    # a ring about each eye tells glasses from an earring or a strand
    for c in (el,er):
        t=np.linspace(0,2*np.pi,48,endpoint=False); hit=0
        for t_ in t: rr=np.linspace(.18,.62,60)*e; p=c+np.outer(rr,ax*np.cos(t_)+nx*np.sin(t_)); hit+=samp(G_,p[:,0][None],p[:,1][None])[0].max()>.45
        lay_.append(hit/48)
    s.glass=lay_
    if max(lay_)<.6 or min(lay_)<.35: return None
    n,lab,st,_=cv2.connectedComponentsWithStats((G_>.3).astype(np.uint8)); big=[k for k in range(1,n) if st[k,4]>.004*e*e]; G_=G_*np.isin(lab,big); P=s.P; tm=lm().t; pt=lambda k:np.einsum('kj,k->j',P[tm[k]],lm().b[k]); br=pt(168); lids=[pt(k) for k in (159,386,145,374)]; piv=np.array([p[0] for p in lids]).max(); x0=max(br[0]+.0035,piv+.012); zc=(lids[0][2]+lids[1][2])/2; tilt=np.radians(4); wrap=.45      # the plane of the frame: before the lids, on the bridge of the nose, its lower edge nearer to the cheeks
    surf=lambda y,z:np.stack([x0+(z-zc)*np.tan(tilt)-wrap*y*y,y,z],-1); H_,W_=312,704; hw,hh=.088,.039; zc-=.007; ys=np.linspace(-hw,hw,W_); zs=np.linspace(zc+hh,zc-hh,H_); Y,Z=np.meshgrid(ys,zs); S=surf(Y,Z)
    for _ in range(2):      # the frame stands before cheeks and brows
        u=project(s.M,S,N); al=samp(G_,u[...,0],u[...,1]); g=G(); T_=g.T[g.on('skin_exterior')]; c=P[T_].mean(1); c=c[(c[:,0]>x0-.05)&(np.abs(c[:,1])<hw)&(np.abs(c[:,2]-zc)<hh)]; from scipy.spatial import cKDTree; f=S[(al>.45)&(np.abs(Y)<.075)][::7]; d_,j_=cKDTree(c[:,1:]).query(f[:,1:]); need=np.percentile((c[j_,0]+.0015-f[:,0])[d_<.004],99) if (d_<.004).sum()>20 else 0; x0+=float(np.clip(need,0,.012)); S=surf(Y,Z)
    u=project(s.M,S,N); al=samp(G_,u[...,0],u[...,1]); In=(lin(s.im/255.)*np.exp(s.hgain)).astype('f4'); col=np.stack([samp(In[...,j],u[...,0],u[...,1]) for j in range(3)],-1)
    on=al>.45; cols=np.nonzero(on.sum(0)>1)[0]; yl,yr=ys[cols.max()],-ys[cols.min()]; yn=np.median(ys[np.nonzero(on[:, np.abs(ys)<.012].any(0))[0]+np.nonzero(np.abs(ys)<.012)[0][0]]) if on[:,np.abs(ys)<.012].any() else 0.; half=min(yl,yr); half=max(min(half,.080),.055); cut=np.abs(ys)>half+.002; al[:,cut]=0; on=al>.45
    m1=on.astype('f4'); l=np.log(np.maximum(col,1e-3)); core=cv2.erode(on.astype(np.uint8),np.ones((3,3))); core=core if core.sum()>300 else on; lp=push(l.astype('f4'),core.astype('f4')); tx=np.dstack([b8(srgb(np.exp(lp))),b8(np.clip((al-.45)*3+.5,0,1))]); D=[]; T=[]; cnt=0; TH_=.0032
    gx,gz=33,9; yy_=np.linspace(-hw,hw,gx); zz_=np.linspace(zc+hh,zc-hh,gz); A_,B_=np.meshgrid(yy_,zz_); F=surf(A_,B_).reshape(-1,3); uv=np.stack([(A_+hw)/(2*hw),(zc+hh-B_)/(2*hh)],-1).reshape(-1,2); i=np.arange(gx*gz).reshape(gz,gx); tr=np.concatenate([np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,3)])
    for off,sg in ((0.,1.),(-TH_,-1.)): nn=np.tile([sg,0,0],(len(F),1)); D.append(np.c_[F+[off,0,0],nn,uv,np.zeros(len(F))]); T.append(tr+cnt); cnt+=len(F)
    cs,_=cv2.findContours(on.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if len(c)<40: continue
        c=c[:,0].astype(float); k=max(8,int(len(c)/6)); from scipy.ndimage import gaussian_filter1d; c=gaussian_filter1d(c,2.,axis=0,mode='wrap')[np.linspace(0,len(c),k,endpoint=False).astype(int)]; y,z=-hw+(c[:,0]+.5)/W_*2*hw,zc+hh-(c[:,1]+.5)/H_*2*hh; f=surf(y,z); d=np.roll(f,-1,0)-np.roll(f,1,0); nn=np.cross(d,[1.,0,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); uv=np.stack([(y+hw)/(2*hw),(zc+hh-z)/(2*hh)],1); D.append(np.c_[f+[.0002,0,0],nn,uv,np.ones(k)]); D.append(np.c_[f-[TH_,0,0],nn,uv,np.ones(k)]); a=np.arange(k); b=(a+1)%k; T.append(np.concatenate([np.stack([a,b,a+k],1),np.stack([b,b+k,a+k],1)])+cnt); cnt+=2*k
    cy,cx_=np.nonzero(core>0); lm_=np.abs(lp[cy,cx_]-np.median(l[core>0],0)).sum(1); j0=np.argsort(lm_)[len(lm_)//50]; bar_=((cx_[j0]+.5)/W_,(cy[j0]+.5)/H_)
    # bars: from the outer end of the frame, where it is highest there, back over the ear
    g=G(); ears=g.G['ears']>.5
    for sg in (1,-1):
        col_=np.nonzero(np.abs(ys*sg-(half-.004))<.004)[0]; r=np.nonzero(on[:,col_].any(1))[0]
        if not len(r): continue
        zt=zs[r.min()]; zh=zt-.0045 if len(r)>8 else zs[int(r.mean())]; hgt=.0022 if (on.sum()/on.shape[0]/on.shape[1])<.075 else .0034; h=surf(np.array(sg*(half-.0015)),np.array(zh)); e_=P[ears&(P[:,1]*sg>0)]; et=e_[e_[:,2].argmax()]; root=e_[np.abs(e_[:,1])<np.percentile(np.abs(e_[:,1]),25)]; ye=np.abs(root[:,1]).mean()+.0035; over=np.array([et[0]-.004,sg*ye,min(et[2]-.004,zh+.006)]); path=[h-[.001,0,0],h*[0,1,1]+[h[0]-.012,sg*.0008,0],(h+over)/2*[1,1,1]+[0,sg*.0015,0],over,over+[-.014,-sg*.001,-.006],over+[-.027,-sg*.004,-.022]]; path=np.array(path); t=np.linspace(0,1,len(path)); tt=np.linspace(0,1,16); path=np.stack([np.interp(tt,t,path[:,k]) for k in range(3)],1); tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); up=np.cross(tg,[0,sg*1.,0]); up/=np.linalg.norm(up,axis=1,keepdims=True); up*=np.sign(up[:,2:3]+1e-9); out=np.tile([0,sg*1.,0],(16,1)); uc=[bar_[0],bar_[1]]; ring=[(1,.5),(1,-.5),(-1,-.5),(-1,.5)]
        for j in range(4):
            (a0,b0),(a1,b1)=ring[j],ring[(j+1)%4]; p0=path+up*(a0*hgt)+out*(b0*.0022); p1=path+up*(a1*hgt)+out*(b1*.0022); nn=up*(a0+a1)/2+out*(b0+b1); nn/=np.linalg.norm(nn,axis=1,keepdims=True); D.append(np.c_[p0,nn,np.tile(uc,(16,1)),np.ones(16)]); D.append(np.c_[p1,nn,np.tile(uc,(16,1)),np.ones(16)]); a=np.arange(15); T.append(np.concatenate([np.stack([a,a+1,a+16],1),np.stack([a+1,a+17,a+16],1)])+cnt); cnt+=32
    d,t=np.concatenate(D),np.concatenate(T); log(s.name,'glasses: rings %.2f %.2f, half width %.0f mm, %d triangles'%(*lay_,half*1000,len(t)),'colour',b8(srgb(np.exp(np.median(l[core>0],0)))).tolist()); return d,t,tx
