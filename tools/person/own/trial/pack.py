import sys,zlib; P='/work/face/engine/people/'; sys.path.insert(0,P+'tools/person')
from gnm_check import read,VT
import numpy as np
from scipy.spatial import cKDTree
F=P+'assets/person/face/'; W=open(F+'people.txt').read().split(); H={w:read(F+w+'.bin') for w in ['face']+W}; M=H['face'][3]
def un(n): 
    q=np.stack([(n>>(10*k))&1023 for k in range(3)],-1).astype(int); q[q>511]-=1024; v=q/511.; return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)
# are the coarser ranges made of places of the finest?
for r in (1,2):
    for w in ('face','kwame'):
        d,i=cKDTree(H[w][3][0][0]['p']).query(H[w][3][r][0]['p']); K=H[w][3][r][0]['x'][:,0]; print('range',r,w,'not in range 0:',{int(k):int((d[K==k]>1e-6).sum()) for k in np.unique(K)})
# weld map of range 0 and what finished places cost
v,t,_,_=M[0]; K=v['x'][:,0]; key=np.round(v['p']*1e6).astype(int); u,first,inv=np.unique(np.c_[key,K],axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); sk=np.nonzero(np.isin(K[first],(0,5)))[0]; print('distinct corners',len(u),'skin and mouth',len(sk))
order=np.argsort(first[sk]); own=first[sk][order]
def cost(P,Q,step):   # difference to the mean head, in steps, the difference to the corner before
    d=np.round((P-Q)/step).astype(int); d=np.diff(d,axis=0,prepend=0); b=d.astype('<i2'); b=b.view(np.uint8).reshape(-1,6).T.tobytes(); return len(zlib.compress(b,9))
for w in W:
    P=H[w][3][0][0]['p']; Q=v['p']; print(w,'bytes of all skin places at .1/.05/.02 mm:',[cost(P[own],Q[own],s) for s in (1e-4,5e-5,2e-5)], 'half the corners', cost(P[own][::2],Q[own][::2],5e-5))
    # normals worked out from the places alone against those in the file
    T=inv[t]; X=P[first]; f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N=np.zeros_like(X); [np.add.at(N,T[:,k],f) for k in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15); n=un(H[w][3][0][0]['n']); a=np.degrees(np.arccos(np.clip((N[inv]*n).sum(1),-1,1))); s=K==0; print('   normals of skin: median %.2f, 95%% %.1f, 99%% %.1f degrees'%tuple(np.percentile(a[s],[50,95,99])))
    dx=H[w][3][0][0]['x'].astype(int)-v['x'].astype(int); s=K==0; print('   openness against the mean head, of 255: rms %.1f, thickness rms %.1f'%(np.sqrt((dx[s][:,1]**2).mean()),np.sqrt((dx[s][:,2]**2).mean())))
    du=np.abs(H[w][3][0][0]['uv'].astype(int)-v['uv']).max(1); dw=(H[w][3][0][0]['w']!=v['w']).any(1)|(H[w][3][0][0]['b']!=v['b']).any(1); print('   uv differ in kinds',{int(k):int((du[K==k]>1).sum()) for k in np.unique(K)},'weights differ',{int(k):int(dw[K==k].sum()) for k in np.unique(K)})
print('---- normals: those of the mean head turned by how the calculated ones turn')
def calc(P): X=P[first]; T=inv[t]; f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N=np.zeros_like(X); [np.add.at(N,T[:,k],f) for k in range(3)]; return (N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15))[inv]
def turn(a,b,x):   # the smallest turn that takes a to b, done to x
    c=np.cross(a,b); d=(a*b).sum(1,keepdims=True); return x*d+np.cross(c,x)+c*(c*x).sum(1,keepdims=True)/np.maximum(1+d,1e-3)
n0=un(v['n']); c0=calc(v['p'])
for w in W:
    h=H[w][3][0][0]; n=un(h['n']); m=turn(c0,calc(h['p']),n0); m/=np.linalg.norm(m,axis=1,keepdims=True); a=np.degrees(np.arccos(np.clip((m*n).sum(1),-1,1))); s=K==0; front=s&(h['p'][:,0]>.05)&(h['p'][:,2]>1.55); print(w,'median %.2f 95%% %.1f 99%% %.1f'%tuple(np.percentile(a[s],[50,95,99])),'front of the face %.2f %.1f %.1f'%tuple(np.percentile(a[front],[50,95,99])))
