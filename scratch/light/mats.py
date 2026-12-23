# linear colour factors per material: what our surface colour would have to be multiplied by to come out of the camera as in the film
from pfit import *
def inv_setup(day): 
    p=dict(P0,expo_d=-.55,expo_e=-.68,a=1.02,k=3.5e-4,sat=.82,vig=.45,g1=.07,g2=.016,g3=.003,dr=.96,db=1.16,er=.945,eb=1.24,hd=.35); return p
D=sys.argv[1]; p=inv_setup(1); obs=[]
rng=np.random.default_rng(1)
for f in sorted(glob.glob(S+D+'/*.npz')):
    n=os.path.basename(f); d=load(f); u,F=aligned(n); ok=cv2.erode((d['film'].max(-1)>4).astype(np.uint8),np.ones((5,5)))>0; i=d['id'].astype(int); m=np.ones((360,640),bool)
    for dy,dx in((0,1),(1,0),(0,-1),(-1,0)): m&=np.roll(i,(dy,dx),(0,1))==i
    g=blk(((d['z']>0)&ok&m&(F[...,2]>.45)&(d['emit'].max(-1)<.02)).astype(float))[...,0]>.99; y,x=np.mgrid[0:90,0:160]; r2=(((x+.5)/160-.5)*640/360*.8)**2+((y+.5)/90-.5)**2; G=glare(d['hdr']); hb=blk(d['hdr']); ub=blk(u); ib=blk(i.astype(float))[...,0].round().astype(int); zb=blk(d['z'])[...,0]
    for c in np.unique(ib[g]):
        k=g&(ib==c); 
        if k.sum()<12: continue
        X=dict(h=hb[k],g=G[k],s=np.full(k.sum(),d['s']),r2=r2[k],lum=np.full(k.sum(),float(d['lum']))); t=np.median(ub[k],0)[::-1]; q=np.zeros(3)     # log factor
        for it in range(14):
            o=np.median(shade(dict(X,h=X['h']*np.exp(q)),p),0)*255; J=np.stack([(np.median(shade(dict(X,h=X['h']*np.exp(q+.05*np.eye(3)[j])),p),0)*255-o)/.05 for j in range(3)],1); st=np.linalg.solve(J+1e-3*np.eye(3)*np.abs(J).max(),t-o); q=np.clip(q+np.clip(st,-.5,.5),-2.5,2.5)
        obs.append((d['s'],c,int(k.sum()),*q,*t,*(np.median(shade(X,p),0)*255),np.median(zb[k])))
O=np.array(obs); np.save(S+'mats.npy',O)
fr=np.unique(O[:,0]); fe={s:0. for s in fr}; ce={}
for it in range(30):
    for c in np.unique(O[:,1]): k=O[:,1]==c; e=O[k,3:6]-np.array([fe[s] for s in O[k,0]])[:,None]; w=np.minimum(O[k,2],400.)**.5; ce[c]=np.array([wmed(e[:,j],w) if False else np.sum(np.sort(e[:,j])*0)+np.interp(.5,(np.cumsum(w[np.argsort(e[:,j])])-w[np.argsort(e[:,j])]/2)/w.sum(),np.sort(e[:,j])) for j in range(3)])
    for s in fr: k=O[:,0]==s; e=(O[k,3:6]-np.array([ce[c] for c in O[k,1]])).mean(1); w=np.minimum(O[k,2],400.)**.5; a=np.argsort(e); fe[s]=float(np.interp(.5,(np.cumsum(w[a])-w[a]/2)/w.sum(),e[a]))
    q=np.median(list(fe.values())); fe={s:v-q for s,v in fe.items()}
print('frame exposure error, EV: median 0, sd %.2f'%(np.std(list(fe.values()))/np.log(2)))
print('%-13s %6s %6s  factor R G B       spread (half the middle 50 %%, in %%)   film code        ours'%('material','blocks','frames'))
for c in sorted(ce,key=lambda c:-O[O[:,1]==c,2].sum()):
    k=O[:,1]==c; n=O[k,2].sum()
    if k.sum()<2 or n<60: continue
    e=O[k,3:6]-np.array([fe[s] for s in O[k,0]])[:,None]; sp=(np.percentile(e,75,0)-np.percentile(e,25,0))/2*100; print('%-13s %6d %6d  %.2f %.2f %.2f      %3.0f %3.0f %3.0f    %s %s'%(names[int(c)],n,k.sum(),*np.exp(ce[c]),*sp,np.median(O[k,6:9],0).round().astype(int),np.median(O[k,9:12],0).round().astype(int)))
for t in 'HEX GRANITE IVY MULCH DECKBRICK HERRINGBONE PAINT SLAB CONCRETE LEAFBED LITTER HEDGE LAWN'.split():
    c=names.index(t); k=O[:,1]==c; print(t,' '.join('%d:%.2f/%.2f/%.2f(%d)'%(o[0],*np.exp(o[3:6]-fe[o[0]]),o[2]) for o in O[k]))
