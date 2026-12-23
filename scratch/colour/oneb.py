# oneb.py DIR PAT: film/ours by material and building over the frames that match, exposure and tint taken from the pale stone of the same picture
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
X=load(sys.argv[1],sys.argv[2]); P=json.load(open(S+'colour/cams.json')); f=X['film'][0]; p=dict(F.CAM) if f=='tour' else dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=0)
if f!='tour': X['lum'][:]=0
c=unphone(invert(X['u'],p),X); o=(X['h']+X['g'])*shade_factor(X,p); L=np.log(np.maximum(c,2e-4)/np.maximum(o,2e-4)); ok=(X['u'].max(1)<238)&(X['u'].min(1)>3); BN=names()
pale=[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE')]
for s in np.unique(X['s']):
    k=X['s']==s; e=np.median(L[k&ok&np.isin(X['m'],pale)],0) if (k&ok&np.isin(X['m'],pale)).sum()>20 else np.median(L[k&ok],0); K=np.stack([X['m'],X['b']],1); u,i,n=np.unique(K[k&ok],axis=0,return_inverse=True,return_counts=True); i=i.ravel(); q=np.nonzero(k&ok)[0]
    print('--',s,'E %.2f %.2f %.2f'%tuple(np.exp(e)))
    for j in np.argsort(-n)[:14]:
        if n[j]>15: g=q[i==j]; print('  %-12s %-22s n %4d at %s x %.2f %.2f %.2f'%(N[u[j][0]],BN.get(u[j][1],'-')[:22],n[j],np.median(X['x'][g],0).round(0),*np.exp(np.median(L[g],0)-e)))
