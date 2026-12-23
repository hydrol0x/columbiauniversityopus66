"""tune.py SECS [mat] : numbers of the lab picture against the film on the brick: tone and hue by distance, contrast by size. Env ENG=folder takes engine frames instead of the lab."""
import sys,os; sys.path.insert(0,sys.path[0]); from view import *
lin=lambda c:((c/255.+.055)/1.055)**2.4; ED=[2.5,4,6,10,16,28]; SG=[(.7,1.4),(1.4,2.8),(2.8,5.6),(5.6,11)]
from gsr import M
def meas(img,m,z):
    a=lin(cv2.GaussianBlur(img,(0,0),1.).astype(float))[...,::-1]; l=np.log(np.maximum(lin(img.astype(float))@[.0722,.7152,.2126],1e-4)); w=m.astype(float); t=[]; c=[]
    def nb(x,s): return cv2.GaussianBlur(x*w,(0,0),s)/np.maximum(cv2.GaussianBlur(w,(0,0),s),1e-3)
    B=[nb(l,p)-nb(l,q) for p,q in SG]
    for p,q in zip(ED[:-1],ED[1:]):
        k=m&(z>=p)&(z<q); ok=k.sum()>400; t.append(np.median(a[k],0) if ok else np.full(3,np.nan)); c.append([b[k].std() if ok else np.nan for b in B])
    return np.array(t),np.array(c)
def load_m(s,mat):
    n=np.load(S+f'full/{s:04d}.npz'); i=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; m=cv2.erode(np.isin(i,[M.index(q) for q in mat]).astype(np.uint8),np.ones((9,9)))>0; return m,n['z']/50.
def run(secs,mat,get,keep=None):
    FT=[];OT=[];FC=[];OC=[]
    for s in secs:
        m,z=load_m(s,mat); png=cv2.imread(S+f'full/{s:04d}.png'); f=png[:,:640]; o=get(s); 
        if o is None: continue
        if o.shape[1]!=640: o=cv2.resize(o,(640,360),interpolation=cv2.INTER_AREA)
        if keep is not None: keep[s]=(f,o)
        a,b=meas(f,m,z); c,d=meas(o,m,z); FT.append(a);FC.append(b);OT.append(c);OC.append(d)
    FT,OT,FC,OC=map(np.array,(FT,OT,FC,OC)); nm=np.nanmedian; b=2
    print('dist   ',' '.join(f'{p}-{q}' for p,q in zip(ED[:-1],ED[1:])))
    for n,T in (('film',FT),('ours',OT)): print(n,'G/G(6-10)',nm(T[...,1]/T[:,b:b+1,1],0).round(2),'R/G',nm(T[...,0]/T[...,1],0).round(2),'B/G',nm(T[...,2]/T[...,1],0).round(2),'G',nm(T[...,1],0).round(3))
    print('contrast ours/film by size (rows: distance)'); print(nm(OC/FC,0).round(2)); print('film contrast',nm(FC,0).round(3).tolist())
if __name__=='__main__':
    secs=list(map(int,sys.argv[1].split(','))); mat=sys.argv[2].split(',') if len(sys.argv)>2 else ['M_HERRINGBONE']; E=os.environ.get('ENG')
    if E: get=lambda s:(cv2.imread(f'{E}/{s:04d}.png')[:,640:] if os.path.exists(f'{E}/{s:04d}.png') else None)
    else:
        L=mk(edge=not os.environ.get('NOEDGE'),gloss=None if os.environ.get('NOEDGE') else [7],tex=None if os.environ.get('NOEDGE') else X+'tex/'); L.ev=float(os.environ.get('EV','.3')); get=lambda s:ours(L,s)
    K={}; run(secs,mat,get,K)
    if os.environ.get('OUT'): cv2.imwrite(os.environ['OUT'],np.vstack([np.hstack(K[s]) for s in secs]),[1,93])
