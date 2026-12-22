import sys,struct,zlib,numpy as np
for n in sys.argv[1:]:
    b=open(f'/home/user/columbiauniversityopus66/assets/models/{n}.mdl','rb').read(); L,s=struct.unpack('<II',b[:8]); a=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(32,-1).T; raw=np.cumsum(a,0,dtype=np.uint8).tobytes()[:L]
    nl=struct.unpack('<i',raw[:4])[0]; o=32
    for l in range(1):
        nv,ni=struct.unpack('<ii',raw[o:o+8]); v=np.frombuffer(raw,np.uint8,nv*32,o+8).reshape(nv,32); p=np.frombuffer(v[:,:12].tobytes(),'<f4').reshape(-1,3); print(n,'lods',nl,'verts',nv,'tris',ni//3,'min',np.round(p.min(0),2),'max',np.round(p.max(0),2))
