import sys; P='/work/face/engine/people/'; sys.path.insert(0,P+'tools/person')
from gnm_check import read,VT
import numpy as np
F=P+'assets/person/face/'
H={w:read(F+w+'.bin') for w in ['face']+open(F+'people.txt').read().split()}
n,pv,look,R=H['face']; print(len(n),n)
for w,(n,pv,look,R) in H.items():
    print(w,'pivot',np.round(pv,4).tolist(),'look',np.round(look,3).tolist())
    print('  ',[(len(v),len(t),s,None if q is None else q.shape) for v,t,s,q in R], 'same tri',[np.array_equal(R[k][1],H['face'][3][k][1]) for k in range(3)],'same uv',[np.array_equal(R[k][0]['uv'],H['face'][3][k][0]['uv']) for k in range(3)],'same bw',[np.array_equal(R[k][0]['w'],H['face'][3][k][0]['w']) for k in range(3)],'same x',[(R[k][0]['x']!=H['face'][3][k][0]['x']).any(0).tolist() for k in range(3)])
R=H['face'][3]
for k,(v,t,s,q) in enumerate(R):
    K=v['x'][:,0]; print('range',k,{int(j):(int((K==j).sum()),int((K[t[:,0]]==j).sum())) for j in np.unique(K)}, 'z',v['p'][:,2].min(),v['p'][:,2].max(),'bones',np.unique(v['b'][v['w']>0]))
    u=np.unique(np.round(v['p'],6),axis=0); print('   distinct places',len(u))
# how different are expressions between heads
for w in H:
    q=H[w][3][0][3]; q0=H['face'][3][0][3]; d=np.linalg.norm(q-q0,axis=2)*1000; print(w,'expression against the mean head mm: max',round(d.max(),2),'rms',round(np.sqrt((d**2).mean()),3), 'largest of',[(n[i],round(float(d[i].max()),1)) for i in np.argsort(-d.max(1))[:5]])
    e=np.linalg.norm(H[w][3][0][0]['p']-H['face'][3][0][0]['p'],axis=1)*1000; print('    neutral differs mm max',round(e.max(),1),'mean',round(e.mean(),2))
