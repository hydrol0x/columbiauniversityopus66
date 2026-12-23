import sys, os, numpy as np; sys.path.insert(0,'tools'); import light_fit as F
d=sys.argv[1]; X=F.gather(d); N=F.materials(); p=dict(F.CAM); obs=[]
for s in np.unique(X['s']):
    for c in np.unique(X['m'][(X['s']==s)&~X['sky']]):
        k=(X['s']==s)&(X['m']==c)&~X['sky']; n=k.sum()
        if n<12 or c>=len(N) or N[c] in F.SKIP: continue
        q=np.zeros(3); Y={a:X[a][k] for a in ('h','g','s','r2','lum')}; t=np.median(X['u'][k],0)[::-1]; sh=lambda q: np.median(F.shade(dict(Y,h=Y['h']*np.exp(q)),p),0)[::-1]
        o0=sh(q)
        for it in range(12):
            o=sh(q); J=np.stack([(sh(q+.05*np.eye(3)[j])-o)/.05 for j in range(3)],1); st=np.linalg.solve(J+1e-3*np.eye(3)*np.abs(J).max(),t-o); q=np.clip(q+np.clip(st,-.6,.6),-2.3,2.3)
        obs.append((s,c,n,*q,*t,*o0,np.median(X['z'][k])))
O=np.array(obs); np.save(d+'.npy',O); fr=np.unique(O[:,0]); ms=np.unique(O[:,1]); fe={s:0. for s in fr}; ce={c:np.zeros(3) for c in ms}
def wm(e,w): a=np.argsort(e); return float(np.interp(.5,(np.cumsum(w[a])-w[a]/2)/w.sum(),e[a]))
for it in range(40):
    for c in ms: k=O[:,1]==c; e=O[k,3:6]-np.array([fe[s] for s in O[k,0]])[:,None]; w=np.minimum(O[k,2],400)**.5; ce[c]=np.array([wm(e[:,j],w) for j in range(3)])
    for s in fr: k=O[:,0]==s; e=(O[k,3:6]-np.array([ce[c] for c in O[k,1]])).mean(1); fe[s]=wm(e,np.minimum(O[k,2],400)**.5)
    q=np.median(list(fe.values())); fe={s:v-q for s,v in fe.items()}
print('exposure, film - ours, EV:',' '.join('%d:%+.2f'%(s,fe[s]/np.log(2)) for s in fr))
for c in sorted(ms,key=lambda c:-O[O[:,1]==c,2].sum()):
    k=O[:,1]==c; n=O[k,2].sum()
    if k.sum()<2 or n<60: continue
    e=O[k,3:6]-np.array([fe[s] for s in O[k,0]])[:,None]; sp=(np.percentile(e,75,0)-np.percentile(e,25,0))/2*100; raw=np.median(O[k,3:6],0)
    print('%-13s %6d %3d  factor %.2f %.2f %.2f  spread %3.0f %3.0f %3.0f  raw %.2f %.2f %.2f  film %s ours %s'%(N[int(c)],n,k.sum(),*np.exp(ce[c]),*sp,*np.exp(raw),np.median(O[k,6:9],0).round().astype(int),np.median(O[k,9:12],0).round().astype(int)))
