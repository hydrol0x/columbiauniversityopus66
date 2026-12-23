import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
X=load(S+'colour/g/lew','tour_*'); p=dict(F.CAM); BN=names(); c=unphone(invert(X['u'],p),X); o=(X['h']+X['g'])*shade_factor(X,p); L=np.log(np.maximum(c,2e-4)/np.maximum(o,2e-4)); ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)
for s in np.unique(X['s']):
    k=ok&(X['s']==s); print('---',s,'frame median x %.2f %.2f %.2f'%tuple(np.exp(np.median(L[k],0))))
    K=np.stack([X['m'],X['b'],(X['x'][:,2]//2).astype(int)],1)[k]; idx=np.nonzero(k)[0]; u,i,n=np.unique(K,axis=0,return_inverse=True,return_counts=True); i=i.ravel()
    for j in np.argsort(-n)[:6]:
        g=idx[i==j]
        if n[j]>60: q=(X['h']/np.maximum(X['a'],.01))[g]; q=np.median(q,0); print('   %-11s %-16s z %3d n %4d film %s ours %s our light R/G %.2f B/G %.2f our albedo %s x %.2f %.2f %.2f'%(N[u[j][0]],BN.get(u[j][1],'-')[:16],u[j][2]*2,n[j],np.median(X['u'][g],0)[::-1].astype(int),np.median(X['r'][g],0)[::-1].astype(int),q[0]/q[1],q[2]/q[1],np.median(X['a'][g],0).round(3),*np.exp(np.median(L[g],0))))
