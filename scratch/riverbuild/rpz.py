import struct,numpy as np
def load(f='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acb992b5f348f473c/assets/world/riverpark.bin'):
    d=open(f,'rb').read(); p=4; S={}
    for k in range(struct.unpack_from('<i',d,0)[0]):
        n=d[p]; nm=d[p+1:p+1+n].decode(); p+=1+n; nv=struct.unpack_from('<i',d,p)[0]; p+=4; v=np.frombuffer(d,np.float32,nv*3,p).reshape(-1,3).astype(float); p+=nv*12; ni=struct.unpack_from('<i',d,p)[0]; p+=4; t=np.frombuffer(d,np.uint32,ni,p).reshape(-1,3); p+=ni*4; S[nm]=(v,t)
    return S
S=load(); A=np.concatenate([v[t] for v,t in S.values()]); N=np.concatenate([[n]*len(t) for n,(v,t) in S.items()])
lo=A[:,:,:2].min(1); hi=A[:,:,:2].max(1)
def at(x,y):
    r=[]
    for k in np.nonzero((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,1]<=y)&(hi[:,1]>=y))[0]:
        a,b,c=A[k]; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9: continue
        u=((b[0]-x)*(c[1]-y)-(c[0]-x)*(b[1]-y))/D; v=((c[0]-x)*(a[1]-y)-(a[0]-x)*(c[1]-y))/D
        if min(u,v,1-u-v)<-1e-6: continue
        r.append((round(u*a[2]+v*b[2]+(1-u-v)*c[2],2),N[k]))
    return max(r) if r else None
