"""decode every exported .mdl of mine: bounds, triangles, materials, sanity"""
import struct, zlib, os, sys, subprocess
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/agentA')
import numpy as np
D='/home/user/columbiauniversityopus66/assets/models/'; names=open(D+'sculpture_index.txt').read().split(); print(len(names),'names, dup:',len(names)-len(set(names)))
for n in names:
    b=open(D+n+'.mdl','rb').read(); L,_=struct.unpack('<II',b[:8]); a=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(32,-1).T; raw=np.cumsum(a.astype(np.uint32),axis=0).astype(np.uint8).tobytes(); k,rad,d0,d1,d2,c,s,_=struct.unpack('<iffffiii',raw[:32]); o=32; t=[]
    for l in range(k):
        nv,ni=struct.unpack('<ii',raw[o:o+8]); o+=8; v=np.frombuffer(raw[o:o+nv*32],np.uint8).reshape(nv,32); P=v[:,:12].copy().view('<f4').reshape(-1,3); o+=nv*32; I=np.frombuffer(raw[o:o+ni*4],'<u4'); o+=ni*4; t.append(ni//3); assert I.max()<nv and np.isfinite(P).all()
        if l==0: lo,hi=P.min(0),P.max(0); M=sorted(set(v[:,27].tolist()))
    print(f"{n:22s} {t} x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.3f}..{hi[2]:.3f} mats {M}")
