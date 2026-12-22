import struct,zlib,sys,numpy as np
def rd(n,root='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab/assets/models/'):
    d=open(root+n+'.mdl','rb').read(); N,st=struct.unpack_from('<2I',d); t=np.frombuffer(zlib.decompress(d[8:]),np.uint8); m=N//st; raw=np.cumsum(t[:m*st].reshape(st,m),1,dtype=np.uint32).astype(np.uint8)
    # cumulative across planes as written: a restarts per plane
    r=raw.T.reshape(-1).tobytes(); nl=struct.unpack_from('<i',r)[0]; o=4; rad=struct.unpack_from('<4f',r,o); o+=16+12
    for l in range(nl):
        nv,ni=struct.unpack_from('<2i',r,o); o+=8; v=np.frombuffer(r,np.uint8,nv*32,o).reshape(nv,32); P=v[:,:12].copy().view('<f4'); o+=nv*32+ni*4; print(n,'lod',l,'tris',ni//3,'lo',P.min(0).round(3),'hi',P.max(0).round(3),'dist',rad)
for n in sys.argv[1:]: rd(n)
