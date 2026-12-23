import struct,numpy as np,pickle,os
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a29814c83781ba031/'
def load():
    d=open(R+'assets/world/ground.bin','rb').read(); p=4; n=struct.unpack_from('<i',d,0)[0]; G={}
    for _ in range(n):
        l=d[p]; nm=d[p+1:p+1+l].decode(); p+=1+l; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(t,3,3); p+=t*36
    return G
G=load()
A=np.concatenate([v for k,v in G.items() if k not in('paint','crosswalk')]); N=sum([[k]*len(v) for k,v in G.items() if k not in('paint','crosswalk')],[])
m=(A[:,:,0].min(1)<-120)&(A[:,:,0].max(1)>-235)&(A[:,:,1].min(1)<110)&(A[:,:,1].max(1)>-60); A2=A[m]; N2=[n for n,q in zip(N,m) if q]
def gz(x,y,al=False):
    a,b,c=A2[:,0,:2],A2[:,1,:2],A2[:,2,:2]; cr=lambda u,v:u[:,0]*v[:,1]-u[:,1]*v[:,0]; p=np.array([[x,y]]); D=cr(b-a,c-a); D=np.where(np.abs(D)<1e-9,1e9,D); u=cr(b-p,c-p)/D; v=cr(c-p,a-p)/D; w=1-u-v; ok=(u>-1e-4)&(v>-1e-4)&(w>-1e-4); z=u*A2[:,0,2]+v*A2[:,1,2]+w*A2[:,2,2]
    L=[(round(float(z[i]),2),N2[i]) for i in np.where(ok)[0]]; return L if al else max(L)[0] if L else None
if __name__=='__main__':
    for y in (-30,-20,-10,-5,0,2,5,10,20,30,40,60,80): print(y,[(x,gz(x,y,1)) for x in (-139,-150,-156,-160,-164,-168,-175,-183)])
