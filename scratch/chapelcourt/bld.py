import struct,sys,numpy as np
def load(p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/assets/world/buildings.bin'):
    d=open(p,'rb').read(); o=0
    def g(f):
        nonlocal o; v=struct.unpack_from('<'+f,d,o); o+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
    def s():
        nonlocal o; n=g('B'); r=d[o:o+n].decode('utf8','replace'); o+=n; return r
    B={}; n=g('i')
    for _ in range(n):
        b={}; b['bin'],b['year'],b['lev']=g('iii'); b['z0'],b['z1'],b['cx'],b['cy']=g('ffff'); b['name'],b['mat'],b['style'],b['type']=s(),s(),s(),s()
        m=g('i'); b['surf']=[]
        for _ in range(m):
            t=chr(g('B')); k=g('B'); p=np.array(struct.unpack_from('<%dh'%(3*k),d,o)).reshape(k,3)*.01+[b['cx'],b['cy'],b['z0']]; o+=6*k; b['surf'].append((t,p))
        B[b['bin']]=b
    return B
import re
STR=2
