import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0317480ab8ea0e40/assets/world/ground.bin','rb').read(); p=0; n=struct.unpack_from('<i',d,p)[0]; p+=4; G={}
for k in range(n):
    L=d[p]; s=d[p+1:p+1+L].decode(); p+=1+L; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[s]=np.frombuffer(d[p:p+t*36],np.float32).reshape(-1,3,3); p+=t*36
def at(x,y):
    o=[]
    for s,T in G.items():
        m=(T[:,:,0].min(1)<=x)&(T[:,:,0].max(1)>=x)&(T[:,:,1].min(1)<=y)&(T[:,:,1].max(1)>=y)
        for q in T[m]:
            try: w=np.linalg.solve(np.array([q[:,0],q[:,1],[1,1,1]],float),[x,y,1])
            except Exception: continue
            if w.min()>=-1e-4: o.append((s,round(float(w@q[:,2]),2)))
    return o
if __name__=='__main__':
    for x,y in ((-76.4,36.3),(-85.9,14.8),(-89.2,14.6),(-86.3,21),(-86.3,26),(-80,14),(-80,16.5),(-72,14),(-70,25),(-88,25),(-95,15),(-70,-20),(-80,-20),(-60,-20),(-52,-62)): print(x,y,at(x,y)[:3])
