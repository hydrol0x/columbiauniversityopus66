import struct,sys,numpy as np
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/assets/world/ground.bin','rb').read(); p=4
x0,y0,x1,y1=map(float,sys.argv[1:5])
for k in range(struct.unpack_from("<i", d, 0)[0]):
    n = d[p]; nm = d[p + 1:p + 1 + n].decode(); p += 1 + n; t = struct.unpack_from("<i", d, p)[0]; p += 4
    a = np.frombuffer(d, np.float32, t * 9, p).reshape(-1, 3, 3); p += t * 36
    lo,hi=a.min(1),a.max(1); m=(lo[:,0]<x1)&(hi[:,0]>x0)&(lo[:,1]<y1)&(hi[:,1]>y0)
    for q,b in zip(a[m],hi[m,2]-lo[m,2]):
        if b>.1 or len(sys.argv)>5: print(nm,np.round(q,2).tolist())
