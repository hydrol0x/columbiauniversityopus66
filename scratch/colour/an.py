"""an.py: separates light and material. obs(dir, cam) -> medians per frame, material, building, facing; solve() -> factor per (material, building), with one unknown light per frame, or per frame and wall plane."""
import sys, os, glob, re, json, numpy as np
sys.path.insert(0,'tools'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); import light_fit as F
S='/tmp/claude-0/s/948675706019/scratchpad/'; N=F.materials(); LUM=F.LUM
def uncurve(slope,half,sh):
    y=np.concatenate([[0],np.geomspace(1e-6,60,6000)]); v=np.minimum(y*(1+sh*y**3)/(y+half),1); i=np.concatenate([[True],np.diff(v)>1e-9]); return v[i],y[i],slope
def invert(u,p):       # display BGR 0..255 -> what stood before the camera's curve (RGB), without exposure and white balance
    d=np.asarray(u,float)[:,::-1]/255@F.INSET; l=(d@LUM)[:,None]; v=l+(d-l)/p['sat']; a,b,s=uncurve(p['slope'],p.get('half',F.HALF),p['shoulder']); y=np.interp(np.clip(v,0,a[-1]),a,b); c=.18*y**(1/s); return c@np.linalg.inv(F.INSET)
LT=[(1000,0),(1080,.36),(1200,.84),(1320,.56),(1440,.38),(1700,.30),(1920,.45),(2160,.45),(2280,.84),(2400,.9)]; PHONE=.14
def unphone(c,X):      # shaders/post.frag, FILMCAM, backwards
    t=X['film']=='tour'; s=(1.08-.52*np.minimum(np.interp(X['s'],*zip(*LT)),.75))[t]; c=c.copy(); g=g1=c[t,1]; r=np.maximum(c[t,0],1e-5)
    for _ in range(6): g=g1/(1-PHONE*np.clip(4-4*s*g/r,0,1))
    c[t,1]=g; return c
def shade_factor(X,p): e=X['s']>=F.NIGHT; return (np.exp2(-X['lum']+np.where(e,p['ee'],p['ed']))*.27*np.maximum(1-p['vig']*X['r2'],.3))[:,None]*np.where(e[:,None],[p['er'],1,p['eb']],[p['dr'],1,p['db']])
def load(d,pat='*'):
    R=[]
    for f in sorted(glob.glob(f'{d}/{pat}.npz')):
        q=np.load(f); n=len(q['z']); fi=os.path.basename(f).split('_')[0]; R.append(dict(s=np.full(n,int(q['sec'])),lum=np.full(n,float(q['lum'])),film=np.full(n,fi),**{k:q[k] for k in ('h','g','u','r','a','n','x','z','m','b','r2')}))
    X={k:np.concatenate([r[k] for r in R]) for k in R[0]}; G,B=geti(); x,n=X['x'],X['n']; j=np.clip(((x[:,1]+900-.3*n[:,1])*2).astype(int),0,G.shape[0]-1); k=np.clip(((x[:,0]+700-.3*n[:,0])*2).astype(int),0,G.shape[1]-1); X['b']=G[j,k].astype(int); return X
NM={1084460:'Avery',1082351:'Barnard Hall',1084471:'Buell',1082165:'Butler',1059496:'Casa Italiana',1084476:'CEPSR',1084475:'Computer Science',1084457:'Dodge',1084466:'Earl',1059498:'East Campus',1089234:'Fairchild',1084459:'Fayerweather',1082163:'Furnald',1084845:'Hartley',1082160:'Wallach',1084468:'Havemeyer',1084469:'Chandler',1083301:'John Jay',1082159:'Kent',1076680:'Law',1082166:'Lerner',1084465:'Lewisohn',1084472:'Low',1084467:'Mathematics',1084474:'Mudd',1084458:'Philosophy',1082164:'Pulitzer',1084461:'Schermerhorn',1084463:'Schermerhorn Ext',1059497:'SIPA',1083610:'Wien',1084846:'Hamilton'}
def geti():      # number of the building in the list (many have no number of their own)
    import cg; G,B=cg.footprints(); return G,B
def names():
    G,B=geti(); L={}; import struct
    for l in open(S+'buildings.txt'):
        t=l.split(); q=re.search(r'x (-?[\d.]+)\.\.(-?[\d.]+)\s+y (-?[\d.]+)\.\.(-?[\d.]+)\s+z \S+\s+(\d+)\s*(.*)',l); L.setdefault(int(t[0]),[]).append((float(q[1])+float(q[2]),float(q[3])+float(q[4]),q[6].strip()))
    D={}
    ys,xs=np.nonzero(G); i=G[ys,xs]; n=np.bincount(i); cx=np.bincount(i,xs)/np.maximum(n,1)/2-700; cy=np.bincount(i,ys)/np.maximum(n,1)/2-900
    for k in range(1,len(B)):
        b=int(B[k]); nm=NM.get(b)
        if not nm and k<len(n) and n[k]:
            c=min(L.get(b,[(0,0,'')]),key=lambda q:abs(q[0]/2-cx[k])+abs(q[1]/2-cy[k])); nm=(c[2] or '#%d'%b)[:20]+' @%.0f,%.0f'%(cx[k],cy[k])
        D[k]=nm or '?'
    return D
def bins():
    D={}
    for l in open(S+'buildings.txt'):
        t=l.split(); D[int(t[0])]=' '.join(t[-3:]) if len(t)>8 else ''
    return D
def facing(n): u=np.abs(n[:,2])>.7; a=np.round(np.degrees(np.arctan2(n[:,1],n[:,0]))/45).astype(int)%8; return np.where(u,np.where(n[:,2]>0,8,9),a)
def obs(X,p,keyb=True,mn=10,zmax=250):
    c=invert(X['u'],p); c=unphone(c,X) if p.get('phone',1) and (X['film']=='tour').any() else c; f=shade_factor(X,p); ours=(X['h']+X['g'])*f; ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)&(X['z']<zmax)&(X['m']<len(N)); L=np.log(np.maximum(c,2e-4)/np.maximum(ours,2e-4)); fc=facing(X['n']); b=X['b'] if keyb else X['b']*0
    K=np.stack([X['s'],X['m'],b,fc],1)[ok]; u,i,n=np.unique(K,axis=0,return_inverse=True,return_counts=True); i=i.ravel(); o=np.argsort(i,kind='stable'); cut=np.split(o,np.cumsum(n)[:-1]); R=[]; idx=np.nonzero(ok)[0]
    for k,q in zip(u,cut):
        if len(q)<mn: continue
        j=idx[q]; R.append((*k,len(q),*np.median(L[j],0),*np.median(X['a'][j],0),*np.median(X['u'][j],0)[::-1],*np.median(X['r'][j],0)[::-1],np.median(X['z'][j])))
    return np.array(R)      # s m b facing n  L3  a3  film3 ours3 z
def wmed(e,w): a=np.argsort(e); c=np.cumsum(w[a]); return float(np.interp(.5,(c-w[a]/2)/c[-1],e[a]))
def solve(O,cell,it=60,ridge=0,anchor=None):      # L = E[cell] + C[material,building]
    w=np.minimum(O[:,4],400)**.5; mk=O[:,1]*1e8+O[:,2]; ck=cell; ms,mi=np.unique(mk,return_inverse=True); cs,ci=np.unique(ck,axis=0,return_inverse=True); ci=ci.ravel(); C=np.zeros((len(ms),3)); E=np.zeros((len(cs),3)); L=O[:,5:8]
    mg=[np.nonzero(mi==k)[0] for k in range(len(ms))]; cg=[np.nonzero(ci==k)[0] for k in range(len(cs))]
    for _ in range(it):
        for k,g in enumerate(cg): E[k]=[wmed(L[g,j]-C[mi[g],j],w[g]) for j in range(3)]
        E-=np.median(E[ci],0) if anchor is None else 0
        for k,g in enumerate(mg):
            q=np.array([wmed(L[g,j]-E[ci[g],j],w[g]) for j in range(3)]); C[k]=q*len(g)/(len(g)+ridge)
    R=L-E[ci]-C[mi]; return ms,C,cs,E,R,mi,ci
def oklab(c):
    c=np.maximum(np.asarray(c,float),0); M=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); l=np.cbrt(c@M.T); return l@np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.8086757660]]).T
def lch(c): q=oklab(c); return np.stack([q[...,0],np.hypot(q[...,1],q[...,2]),np.degrees(np.arctan2(q[...,2],q[...,1]))%360],-1)
