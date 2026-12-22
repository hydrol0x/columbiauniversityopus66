# the same factors for things the outline match leaves out (ground cover, mulch, kerbs, one wall), from whole regions of a frame
from pfit import *
O=np.load(S+'mats.npy'); src=open('mats.py').read(); a=src.index("fr=np.unique(O[:,0])"); b=src.index("print('frame exposure"); exec(src[a:b]); exec(src[src.index("def inv_setup"):src.index("D=sys.argv[1]")]); p=inv_setup(1)
def factor(d,k,film):
    y,x=np.mgrid[0:360,0:640]; r2=(((x+.5)/640-.5)*640/360*.8)**2+((y+.5)/360-.5)**2; G=cv2.resize(glare(d['hdr']).reshape(90,160,9),(640,360)).reshape(360,640,3,3); j=np.argwhere(k); 
    if len(j)>4000: j=j[np.random.default_rng(0).choice(len(j),4000,replace=False)]
    q_=(j[:,0],j[:,1]); X=dict(h=d['hdr'][q_],g=G[q_],s=np.full(len(j),d['s']),r2=r2[q_],lum=np.full(len(j),float(d['lum']))); t=np.median(film[q_],0)[::-1]; q=np.zeros(3); o0=None
    for it in range(20):
        o=np.median(shade(dict(X,h=X['h']*np.exp(q)),p),0)*255; o0=o if o0 is None else o0; J=np.stack([(np.median(shade(dict(X,h=X['h']*np.exp(q+.05*np.eye(3)[c])),p),0)*255-o)/.05 for c in range(3)],1); q=np.clip(q+np.clip(np.linalg.solve(J+1e-3*np.eye(3)*np.abs(J).max(),t-o),-.5,.5),-3,3)
    return q,t,o0
N=names; H=N.index('HEX'); T={}
def add(t,d,k,film,mn=250):
    if k.sum()<mn or d['s'] not in fe: return
    q,f,o=factor(d,k,film); T.setdefault(t,[]).append((d['s'],int(k.sum()),*np.exp(q-fe[d['s']]),*f,*o))
for f in sorted(glob.glob(S+'d6/*.npz')):
    d=load(f); i=d['id'].astype(int); film=cv2.GaussianBlur(d['film'],(0,0),.7).astype(float); ok=(d['film'].max(-1)>4); er=lambda m,n:cv2.erode(m.astype(np.uint8),np.ones((n,n)))>0; cl=lambda m,n:cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((n,n)))>0; y,x=np.mgrid[0:360,0:640]; z=d['z']
    iv=er(cl(i==N.index('IVY'),5),5)&(i==N.index('IVY'))&(z<25); add('IVY',d,iv&ok,film); add('MULCH',d,er(i==N.index('MULCH'),3)&(z<25)&ok,film,150)
    hx=i==H; near=cv2.dilate(hx.astype(np.uint8),np.ones((31,31)))>0; add('KERB College Walk',d,er((i==N.index('LIMESTONE'))&near&(y>215)&(z<16),3)&ok,film,150)
    add('HEX',d,er(hx,5)&(z<25)&ok,film,600)
    for c in('DECKBRICK','HERRINGBONE'): add(c,d,er(i==N.index(c),5)&(z<25)&ok,film,1500)
    add('PLASTIC',d,er(i==N.index('PLASTIC'),5)&(z<20)&ok,film,600)
    if d['s'] in(640,634): add('WALL tour 640',d,er(i==N.index('LIMESTONE'),7)&(x<230)&ok,film)
for t,v in T.items():
    v=np.array(v); w=np.minimum(v[:,1],4000)**.5; e=np.log(v[:,2:5]); m=[np.interp(.5,(np.cumsum(w[a])-w[a]/2)/w.sum(),e[a,j]) for j in range(3) for a in [np.argsort(e[:,j])]]; sp=(np.percentile(e,75,0)-np.percentile(e,25,0))/2*100
    print('%-18s px %7d frames %2d  factor %.2f %.2f %.2f  spread %2.0f %2.0f %2.0f %%   film %s ours %s'%(t,v[:,1].sum(),len(v),*np.exp(m),*sp,np.median(v[:,5:8],0).round().astype(int),np.median(v[:,8:],0).round().astype(int)))
    print('     ',' '.join('%d:%.2f/%.2f/%.2f'%(o[0],*o[2:5]) for o in v))
