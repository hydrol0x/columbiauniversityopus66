import struct,numpy as np,sys
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6b09d27a6f66bde/assets/world/ground.bin','rb').read();p=0
def g(f):
    global p; v=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
n=g('i');S={}
for _ in range(n):
    k=g('B'); nm=d[p:p+k].decode(); p+=k; t=g('i'); S[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(t,3,3); p+=t*36
if __name__=='__main__':
    print({k:len(v) for k,v in S.items()})
    x0,y0,x1,y1=map(float,sys.argv[1:5])
    for k,v in S.items():
        c=v.mean(1); m=(c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1)
        if m.sum(): q=v[m].reshape(-1,3); print(k,m.sum(),'x',q[:,0].min(),q[:,0].max(),'y',q[:,1].min(),q[:,1].max(),'z',q[:,2].min(),q[:,2].max())
