import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab/assets/world/ground.bin','rb').read(); o=0
n=struct.unpack_from('<i',d,o)[0]; o=4; T=[]
for k in range(n):
    l=struct.unpack_from('<B',d,o)[0]; o+=1; s=d[o:o+l].decode(); o+=l; t=struct.unpack_from('<i',d,o)[0]; o+=4
    a=np.frombuffer(d,'<f4',t*9,o).reshape(-1,3,3).astype(float); o+=t*36; T.append((s,a))
def gz(x,y,k=2):
    r=[]
    for s,a in T:
        m=(a[:,:,0].min(1)<=x)&(a[:,:,0].max(1)>=x)&(a[:,:,1].min(1)<=y)&(a[:,:,1].max(1)>=y)
        for t in a[m]:
            M=np.array([t[:,0],t[:,1],[1,1,1]])
            try: l=np.linalg.solve(M,[x,y,1])
            except Exception: continue
            if (l>-1e-4).all(): r.append((round(float(l@t[:,2]),2),s))
    return sorted(r,reverse=True)[:k]
if __name__=='__main__':
    for q in [(63,0),(60,0),(63,10),(68,11),(73,10),(76,10),(79,11),(80.2,13),(82,13),(86,13),(86,14),(86,15),(86,17),(92.6,13),(94,11),(97,10),(101,10),(105,8),(108,6),(110,3),(110,-2),(110,-6),(105,-8.5),(101,-10),(97,-10),(94,-11),(92.6,-13.5),(86,-13.5),(86,-15),(80,-13.5),(78,-11),(74,-10),(68,-11),(63,-11),(63,5),(65,5),(65.5,8)]: print(q,gz(*q))
