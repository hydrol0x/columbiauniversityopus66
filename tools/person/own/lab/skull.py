# the outline of the picture tells the skull of those with little or no hair; and what is on the head
from skin import *
def beard_zone(s):
    """1 where hair in the picture would be beard: below the ears' middle, about jaw, mouth and chin and what hangs from them"""
    N=len(s.im); P=s.p; ax=P[152,:2]-P[10,:2]; h=np.linalg.norm(ax); ax=ax/h; q=[P[k,:2] for k in (132,58,172,136,150,149,176,148,152,377,400,378,379,365,397,288,361)]; w=[(k-P[152,:2])@np.array([ax[1],-ax[0]]) for k in q]; pts=[P[116,:2],P[50,:2],P[205,:2]*.5+P[98,:2]*.5,P[98,:2],P[2,:2],P[327,:2],P[425,:2]*.5+P[327,:2]*.5,P[280,:2],P[345,:2],P[361,:2],P[288,:2],P[397,:2]+ax*h*.10,P[379,:2]+ax*h*.55,P[152,:2]+ax*h*.70,P[150,:2]+ax*h*.55,P[172,:2]+ax*h*.10,P[58,:2],P[132,:2]]; m=np.zeros((N,N),np.uint8); cv2.fillPoly(m,[np.round(np.array(pts)*16).astype(int)],255,cv2.LINE_AA,4); return cv2.GaussianBlur(m,(0,0),max(1.,h*.012))/255.
def skull(s,log=print):
    g=G(); o=s.fit; N=len(s.im); V=s.V if hasattr(s,'V') else warp_free(shape(o.ci,o.ce),o,s.p); ext=(g.G['skin_exterior']>.5)&~(g.G['ears']>.5); C=V[ext&(np.abs(g.V0[:,1]-.335)<.006)].mean(0); C=np.array([V[ext][:,0].mean()*0+C[0],C[1],(V[ext&(np.abs(g.V0[:,1]-.335)<.006)][:,2].min()+V[ext&(np.abs(g.V0[:,1]-.335)<.006)][:,2].max())/2]); f=C-o.cam.eye(); f/=np.linalg.norm(f); up=np.array([0,1.,0]); R=np.cross(f,up); R/=np.linalg.norm(R); U=np.cross(R,f)      # R: right in the picture = own left
    m=s.mask; s.bz=beard_zone(s) if not hasattr(s,'bz') else s.bz; hair=np.clip(np.maximum(m[...,1],.6*s.hair),0,1); H=np.clip(1-m[...,0]-.0*m[...,4],0,1); psi=np.radians(np.linspace(-100,100,81)); t=np.linspace(.05,.36,420); D=np.sin(psi)[:,None]*R+np.cos(psi)[:,None]*U; X=C+t[None,:,None]*D[:,None]; u=o.cam(X.reshape(-1,3)).reshape(len(psi),len(t),3); q=lambda a:samp(a.astype('f4'),u[...,0],u[...,1]); h,ins,hh,cl,skn=q(H),q(s.ins),q(hair),q(m[...,4]+m[...,5]),q(m[...,3]+m[...,2])
    ro=np.full(len(psi),np.nan); cut=np.zeros(len(psi),bool); kind=np.zeros((len(psi),3))
    for i in range(len(psi)):
        on=(h[i]>.5)&(ins[i]>.5); k=0
        while k<len(t) and not on[k]: k+=1
        j=k
        while j<len(t) and on[min(len(t)-1,j)]: j+=1
        if k>=len(t) or j<=k: continue
        ro[i]=t[j-1]; cut[i]=ins[i][min(j+4,len(t)-1)]<.5; a=max(0,j-1-int(.012/(t[1]-t[0]))); kind[i]=[hh[i][a],cl[i][a],skn[i][a]]
    # the head's own reach in those directions, as the camera sees its outline: the farthest corner in each direction of the picture
    W=V[ext]-C; a=np.arctan2(W@R,W@U); k=o.cam(V[ext]); c0=o.cam(C[None])[0]; r=np.hypot(W@R,W@U)*(c0[2]/k[:,2]); rin=np.array([r[np.abs(a-p)<np.radians(3)].max() if (np.abs(a-p)<np.radians(3)).any() else np.nan for p in psi]); th=ro-rin; mid=np.abs(psi)<np.radians(50); s.crown=np.nanmean(kind[mid],0); tm=np.nanmedian(th[mid&~cut]) if (mid&~cut).any() else .02; s.top0=tm; s.cutfrac=cut[mid].mean()
    hf,cf,sf=s.crown; what='cloth' if cf>.5 and cf>hf else 'bald' if hf<.3 and sf>.4 else 'hair'
    # shorn: hair, but as thin as a shadow. The skull under it is not known; a head whose outline runs within a centimetre of the likeliest skull and whose hair is seen as skin at the edge
    s.hairarea=float((hair*(1-s.bz)>.5).sum()/max(1,(m[...,3]>.5).sum()))
    if what=='hair' and tm<.006 and cut[mid].mean()<.5 and s.hairarea<.24: what='shaved'
    s.what=what; want={'bald':0.,'shaved':.0025,'hair':None,'cloth':None}[what]; mv=np.zeros(len(psi)); x=th.copy(); x[cut]=np.nan; side=np.abs(psi)>np.radians(72); x[side&(kind[:,0]<.5)&(what!='bald')]=np.nan
    if (~np.isnan(x)).sum()>8:
        x=np.interp(psi,psi[~np.isnan(x)],x[~np.isnan(x)]); x=cv2.GaussianBlur(x[None].astype('f4'),(0,0),3)[0]
        if want is not None: mv=np.clip(x-want,-.022,.022)
        else: mv=np.minimum(0,np.clip(x-(.007 if what=='hair' else .004),-.02,0))      # hair is never thinner than that: the skull was too large
    s.skullmove=mv; d=V-C; l=np.linalg.norm(d,axis=1); a=np.arctan2(d@R,d@U); n=d/np.maximum(l,1e-9)[:,None]; fr=-(n@f); off=np.hypot(n@R,n@U); w=A.smooth(np.radians(108),np.radians(80),np.abs(a)); w=(w*A.smooth(.1,.5,off)+(1-A.smooth(.1,.5,off)))*A.smooth(.97,.45,fr)*A.smooth(-.45,.15,n@U)*ext; my=mv[mid].mean()*.6; y=np.interp(a,psi,mv); y=y*A.smooth(.05,.75,off)+my*(1-A.smooth(.05,.75,off)); fl=A.spread(g,(y*w)[:,None],ext*1.,25)[:,0]; V2=V+n*fl[:,None]; keep=spread_ears(g,V2-V); s.V=g.settle(V+keep); log(s.name,'%s (hair %.2f of the face) | crown hair %.2f cloth %.2f skin %.2f, outline over the skull %.0f mm, skull moved %.0f..%.0f mm'%(what,s.hairarea,*s.crown,tm*1000,mv.min()*1000,mv.max()*1000)); return s
def spread_ears(g,D):
    """ears go along with the skin about them"""
    e=(g.G['ears']>.5); D=D.copy(); sk=(g.G['skin']>.5)*1.
    for q in (1,-1): m=e&(g.V0[:,0]*q>0); near=~e&(np.linalg.norm(g.V0-g.V0[m].mean(0),axis=1)<.04)&(sk>0)&(np.abs(g.V0[:,0])>.045); D[m]=D[near].mean(0)
    return D
