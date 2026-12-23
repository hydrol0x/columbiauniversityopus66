import numpy as np,struct,zlib,sys
from scipy.spatial import cKDTree
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/assets/models/'
def load(n):
    b=open(W+n+'.mdl','rb').read(); L,st=struct.unpack('<II',b[:8]); a=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(32,-1).T; raw=np.cumsum(a,axis=0,dtype=np.uint8).tobytes(); nl,=struct.unpack('<i',raw[:4]); o=32; nv,ni=struct.unpack('<ii',raw[o:o+8]); o+=8
    for stride in (32,28,24,36,40):
        i=np.frombuffer(raw,'<u4',ni,o+nv*stride)
        if i.max()==nv-1: break
    v=np.frombuffer(raw,np.uint8,nv*stride,o).reshape(nv,stride); return v[:,:12].copy().view('<f4').astype(float),i.reshape(-1,3),stride
V,I,st=load('alma_mater'); print(V.shape,st,V.min(0).round(2),V.max(0).round(2))
T=V[I]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); rs=np.random.RandomState(1); k=rs.choice(len(T),60000,p=ar/ar.sum()); u=rs.rand(60000,2); u[u.sum(1)>1]=1-u[u.sum(1)>1]; S=T[k,0]+(T[k,1]-T[k,0])*u[:,:1]+(T[k,2]-T[k,0])*u[:,1:]
a=np.load('../posts/pts.npy')[:,:3]; m=(abs(a[:,0]+.3)<1.5)&(abs(a[:,1]+52.6)<1.7)&(a[:,2]>46.45); L=a[m]; print('lidar',len(L)); K=cKDTree(S)
from scipy.optimize import minimize
def f(p): d=K.query(L-p)[0]; return np.minimum(d,.35)
for y0 in (-53.4,-52.9,-52.4,-51.9):
    r=minimize(lambda p:(f(p)**2).mean(),[-.3,y0,44.85],method='Nelder-Mead',options=dict(initial_simplex=[[-.3,y0,44.85],[-.1,y0,44.85],[-.3,y0+.25,44.85],[-.3,y0,45.0]],xatol=.004,fatol=1e-7)); print(y0,r.x.round(3),'rms %.3f median %.3f'%(r.fun**.5,np.median(f(r.x))))
g=a[(abs(a[:,0]+.3)<6)&(abs(a[:,1]+55.5)<.8)]; print('ground in front',np.percentile(g[:,2],[10,50,90]).round(2))
for x in np.arange(-56,-50,.25): 
    s=a[(abs(a[:,1]-x)<.125)&(abs(a[:,0]+.3)>2.0)&(abs(a[:,0]+.3)<6)]; print(round(x,2),len(s),np.median(s[:,2]).round(2) if len(s) else '',end=' | ')
