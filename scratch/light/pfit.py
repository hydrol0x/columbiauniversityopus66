# fits the camera's numbers so that the distributions of finished colour meet the film's: L, a, b quantiles per hour and distance band, class medians, sky
from metric import *
from scipy.optimize import least_squares
A_=np.log(np.array([1.,1,1]))
def glare(h,S=(.004,.016,.06)):
    P=pyr(h); H=h.shape[0]; out=[]
    for s in S:
        t=np.log2(s*H)-1; k=int(np.floor(t)); f=t-k
        if k<0: k,f=0,0.
        if k>4: k,f=4,1.
        out.append(cv2.resize(P[k],(160,90),interpolation=cv2.INTER_LINEAR if P[k].shape[1]<160 else cv2.INTER_AREA)*(1-f)+cv2.resize(P[k+1],(160,90),interpolation=cv2.INTER_LINEAR if P[k+1].shape[1]<160 else cv2.INTER_AREA)*f)
    return np.stack(out,-2)
def build(D,every=None):
    X={k:[] for k in 'h g u z m s r2 sky ds lum'.split()}; rng=np.random.default_rng(0)
    for f in sorted(glob.glob(S+D+'/*.npz')):
        n=os.path.basename(f); d=load(f); u,F=aligned(n); ok=cv2.erode((d['film'].max(-1)>4).astype(np.uint8),np.ones((5,5)))>0; geo=d['z']>0; i=d['id'].astype(int); m=np.ones((360,640),bool)
        for dy,dx in((0,1),(1,0),(0,-1),(-1,0)): m&=np.roll(i,(dy,dx),(0,1))==i
        g=blk((geo&ok&m&(F[...,2]>.45)&(d['emit'].max(-1)<.02)).astype(float))[...,0]>.99; sk=cv2.erode((blk((~geo&ok).astype(float))[...,0]>.99).astype(np.uint8),np.ones((3,3)))>0
        y,x=np.mgrid[0:90,0:160]; r2=(((x+.5)/160-.5)*640/360*.8)**2+((y+.5)/90-.5)**2; G=glare(d['hdr']); hb=blk(d['hdr']); ub=blk(u); fb=blk(d['film']); dist=blk(np.minimum(cv2.distanceTransform(geo.astype(np.uint8),cv2.DIST_L2,3),200))[...,0]; zb=blk(d['z'])[...,0]; ib=blk(i.astype(float))[...,0].round().astype(int)
        for q,film,N in((g,ub,900),(sk,fb,160)):
            j=np.argwhere(q)
            if len(j)<60: continue
            j=j[rng.choice(len(j),min(N,len(j)),replace=False)]; a=(j[:,0],j[:,1]); X['h'].append(hb[a]); X['g'].append(G[a]); X['u'].append(film[a]); X['z'].append(zb[a]); X['m'].append(ib[a]); X['s'].append(np.full(len(j),d['s'])); X['r2'].append(r2[a]); X['sky'].append(np.full(len(j),q is sk)); X['ds'].append(dist[a]); X['lum'].append(np.full(len(j),float(d['lum'])))
    return {k:np.concatenate(v) for k,v in X.items()}
Mg=M; Ig=I
P0=dict(expo_d=-.38,expo_e=-.60,a=.835,k=1e-4,sat=.85,vig=.58,g1=.03,g2=.008,g3=.01,dr=.95,db=1.11,er=.95,eb=1.11); B_=1.45
def shade(X,p):
    e=X['s']>=1020; c=X['h']+X['g'][:,0]*p['g1']+X['g'][:,1]*p['g2']+X['g'][:,2]*p['g3']; ex=np.where(e,p['expo_e'],p['expo_d']); c=c*(np.exp2(-X['lum']+ex)*.27*np.maximum(1-p['vig']*X['r2'],.3))[:,None]*np.where(e[:,None],[p['er'],1,p['eb']],[p['dr'],1,p['db']])
    y=np.minimum((np.maximum(c@Mg,1e-7)/.18)**p['a'],60); v=np.minimum(y*(1+p['k']*y**3)/(y+B_),1); l=(v@Lw)[:,None]; t=np.clip((l-p.get('h0',.6))/(1-p.get('h0',.6)),0,1); return np.clip((l+(v-l)*p['sat']*(1-p.get('hd',0)*t*t*(3-2*t)))@Ig,0,1)      # rgb
def labf(rgb): return lab((rgb[None,:,::-1]*255).astype(np.float32))[0]
Q=np.r_[.02,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98]
class Fit:
    def __init__(s,X,tr=None):
        k=np.ones(len(X['s']),bool) if tr is None else np.isin(X['s'],tr); s.X={q:v[k] for q,v in X.items()}; X=s.X; s.U=lab(X['u'][None].astype(np.float32))[0]; s.G=[]; sky=X['sky']
        for a,b in((0,1020),(1020,2021)):
            for z0,z1 in((0,12),(12,30),(30,80),(80,500)): g=~sky&(X['s']>=a)&(X['s']<b)&(X['z']>=z0)&(X['z']<z1); s.G.append((np.nonzero(g)[0],1.)) if g.sum()>800 else None
            g=~sky&(X['s']>=a)&(X['s']<b)&(X['z']>25)&(X['ds']<14); s.G.append((np.nonzero(g)[0],1.)) if g.sum()>400 else None
        s.K=[]
        for a,b in((0,1020),(1020,2021)):
            for c in np.unique(X['m'][~sky]):
                g=np.nonzero(~sky&(X['m']==c)&(X['s']>=a)&(X['s']<b))[0]
                if len(g)>150 and names[c] not in('GLASS','GLOBE','LAMPGLOW','CURTAINWALL','LITROOM'): s.K.append((g,min(1,(len(g)/2000)**.5)))
        s.S=[np.nonzero(sky&(X['s']>=a)&(X['s']<b))[0] for a,b in((0,500),(500,1020),(1020,1420),(1420,2021))]
    def res(s,p,parts=False):
        L=labf(shade(s.X,p)); r=[]; n=[]
        for g,w in s.G:
            d=np.quantile(L[g],Q,0)-np.quantile(s.U[g],Q,0); r.append((d*[1,1.5,1.5]).ravel()*w/3)
        a=np.concatenate(r); 
        b=np.concatenate([(np.median(L[g],0)-np.median(s.U[g],0))*w*.7 for g,w in s.K]); b=np.sign(b)*np.minimum(np.abs(b),6)
        c=np.concatenate([(np.quantile(L[g],[.25,.5,.75],0)-np.quantile(s.U[g],[.25,.5,.75],0)).ravel()*.35 for g in s.S if len(g)>300])
        return (a,b,c) if parts else np.concatenate([a,b,c])
def fit(F,p,free,lo={},hi={}):
    sc={'k':1e-4,'g1':.02,'g2':.01,'g3':.01}; x0=np.array([p[q]/sc.get(q,1) for q in free]); f=lambda x:F.res({**p,**{q:v*sc.get(q,1) for q,v in zip(free,x)}}); L=[lo.get(q,-5 if q[:2]=='ex' else 0) for q in free]; H=[hi.get(q,50) for q in free]
    r=least_squares(f,np.clip(x0,np.array(L)+1e-6,H),bounds=(L,H),diff_step=.01,loss='soft_l1',f_scale=3.,max_nfev=40); return {**p,**{q:float(v*sc.get(q,1)) for q,v in zip(free,r.x)}}
def show(t,F,p): a,b,c=F.res(p,True); rm=lambda v:np.sqrt((v**2).mean()); print(f'{t:14} distributions {rm(a):.2f}  classes {rm(b):.2f}  sky {rm(c):.2f}   '+' '.join(f'{k} {v:.4g}' for k,v in p.items()),flush=True)
if __name__=='__main__':
    p=S+'pf_%s.npz'%sys.argv[1]
    X=build(sys.argv[1]) if not os.path.exists(p) else dict(np.load(p)); np.savez(p,**X); ss_=np.unique(X['s']); te=ss_[::4]; tr=np.setdiff1d(ss_,te); Ft,Fe,Fa=Fit(X,tr),Fit(X,te),Fit(X)
    show('start, all',Fa,P0); pr=['expo_d','expo_e','a','k','sat','vig','dr','db','er','eb']
    q=fit(Ft,P0,pr); show('fit on 3/4',Ft,q); show('  start on held-out',Fe,P0); show('  held-out',Fe,q)
    q2=fit(Ft,q,pr+['g1','g2','g3']); show('+ glare',Ft,q2); show('  held-out',Fe,q2)
    q3=fit(Fa,q2,pr+['g1','g2','g3']); show('all frames',Fa,q3)
