# fr.py DIR [min]: every frame: per material/building colour of film (phone shift removed) over ours, both as linear light, relative to the pale stone of the same frame
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
X=load(sys.argv[1],'*'); BN=names(); mn=int(sys.argv[2]) if len(sys.argv)>2 else 120; ST=[N.index(m) for m in ('LIMESTONE','PALESTONE','JURA','TERRACOTTA')]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); U=lin(X['u']/255.); R=lin(X['r']/255.)
if X['u'].max()<=1.5: U=X['u']; 
B=False
for f in np.unique(X['s']):
    k=X['s']==f; st=k&np.isin(X['m'],ST)
    if st.sum()<80: st=k&(X['m']!=N.index('LAWN')) 
    su,sr=np.median(U[st],0)[::-1],np.median(R[st],0)[::-1]; print('== %d stone n %d film/ours light R G B %s'%(f,st.sum(),(su/sr/(su/sr).mean()).round(2)))
    K=np.stack([X['m'][k],X['b'][k]],1); u,i,n=np.unique(K,axis=0,return_inverse=True,return_counts=True); i=i.ravel(); q=np.nonzero(k)[0]
    for j in np.argsort(-n):
        if n[j]<mn: break
        z=q[i==j]; a,b=np.median(U[z],0)[::-1]/su,np.median(R[z],0)[::-1]/sr; print('  %-13s%-22s n %5d film/stone %s ours/stone %s ratio %s'%(N[u[j][0]],BN.get(u[j][1],'-')[:21],n[j],a.round(2),b.round(2),(a/b).round(2)))
