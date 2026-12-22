import struct,numpy as np,sys,zlib
want=int(sys.argv[1]); b=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825/assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; r=struct.unpack_from('<'+f,b,p); p+=struct.calcsize('<'+f); return r
n,=g('i'); print(n)
for k in range(n):
    bn,yr,lv,z0,z1,cx,cy=g('iiiffff')
    for q in range(4): l,=g('B'); p+=l
    ns,=g('i'); S=[]
    for s in range(ns):
        t,m=g('cB'); a=np.frombuffer(b,np.int16,m*3,p).reshape(-1,3)/100+[cx,cy,z0]; p+=m*6; S.append((t,a))
    if bn==want:
        print(bn,yr,z0,z1,cx,cy)
        for t,a in S: print(t.decode(),' '.join('(%.2f %.2f %.2f)'%tuple(v) for v in a))
