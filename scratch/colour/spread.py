import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import cv2
X=load(sys.argv[1]); p=dict(F.CAM); B=bins(); lab=lambda u: F.lab(u)
U,V=lab(X['u']),lab(X['r']); fc=facing(X['n']); K=np.stack([X['s'],X['m'],X['b'],fc],1); k=(X['z']<60)&(X['u'].max(1)<240)&(X['m']<len(N)); u,i,n=np.unique(K[k],axis=0,return_inverse=True,return_counts=True); i=i.ravel(); o=np.argsort(i,kind='stable'); D={}; idx=np.nonzero(k)[0]
for q,g in zip(u,np.split(o,np.cumsum(n)[:-1])):
    if len(g)<40: continue
    g=idx[g]; a,b=U[g],V[g]; iq=lambda v: (np.percentile(v,84,0)-np.percentile(v,16,0))/2
    D.setdefault((q[1],q[2]),[]).append((len(g),*iq(a),*iq(b),np.median(np.hypot(*a[:,1:].T)),np.median(np.hypot(*b[:,1:].T)),*np.median(a,0),*np.median(b,0)))
R=[]
for (m,b),v in D.items():
    v=np.array(v); w=v[:,0]
    if w.sum()<400 or len(v)<2: continue
    R.append((w.sum(),N[int(m)],B.get(int(b),'')[-24:] if b else '-',len(v),*[np.average(v[:,j],weights=w) for j in range(1,15)]))
R.sort(key=lambda r:-r[0]); print('%-12s %-24s %6s | spread within a wall: L film ours  a film ours  b film ours | chroma film ours | median Lab film / ours'%('','','n'))
for r in R[:70]: print('%-12s %-24s %6d %3d | %4.1f %4.1f  %4.1f %4.1f  %4.1f %4.1f | %4.1f %4.1f | %3.0f %+3.0f %+3.0f / %3.0f %+3.0f %+3.0f'%(r[1],r[2],r[0],r[3],r[4],r[7],r[5],r[8],r[6],r[9],r[10],r[11],*r[12:18]))
