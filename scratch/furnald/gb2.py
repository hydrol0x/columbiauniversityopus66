import struct,numpy as np
def load(p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3/assets/world/ground.bin'):
    d=open(p,'rb').read(); o=4; n=struct.unpack('<i',d[:4])[0]; out={}
    for i in range(n):
        L=d[o]; s=d[o+1:o+1+L].decode(); o+=1+L; k=struct.unpack('<i',d[o:o+4])[0]; o+=4
        out[s]=np.frombuffer(d,np.float32,k*9,o).reshape(-1,3,3); o+=k*36
    return out
G=load()
def at(x,y):
    r=[]
    for s,t in G.items():
        if not len(t): continue
        a,b,c=t[:,0],t[:,1],t[:,2]; m=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,1].min(1)<=y)&(t[:,:,1].max(1)>=y)
        for q in t[m]:
            M=np.array([[q[1][0]-q[0][0],q[2][0]-q[0][0]],[q[1][1]-q[0][1],q[2][1]-q[0][1]]],float)
            if abs(np.linalg.det(M))<1e-9: continue
            u,v=np.linalg.solve(M,[x-q[0][0],y-q[0][1]])
            if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6: r.append((s,round(float(q[0][2]+u*(q[1][2]-q[0][2])+v*(q[2][2]-q[0][2])),2)))
    return r
if __name__=='__main__':
    P=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/pts.npy')
    for y in (-136,-140,-144,-150,-160,-170,-180,-186,-189,-191.5,-194,-200,-210):
        for x in (-126,-122,-120,-119.2,-118.7):
            q=P[(abs(P[:,0]-x)<.5)&(abs(P[:,1]-y)<.8),2]; print(y,x,at(x,y),round(float(np.percentile(q,25)),2) if len(q) else None)
    print(P.min(0),P.max(0)); st=np.concatenate([G['road'],G['sidewalk']]).reshape(-1,3)
    from scipy.spatial import cKDTree
    T=cKDTree(st[:,:2])
    for y in range(-260,-60,12):
        r=[]
        for x in range(-160,-118,5):
            q=P[(abs(P[:,0]-x)<1)&(abs(P[:,1]-y)<1),2]
            a=[z for s,z in at(x,y) if s in('road','sidewalk','median')]
            r.append('%5.2f'%(a[0]-np.percentile(q,20)) if len(q)>2 and a else '  .  ')
        print(y,' '.join(r))
