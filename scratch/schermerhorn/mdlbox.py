import zlib,struct,sys,numpy as np
for n in sys.argv[1:]:
    d=open(f'assets/models/{n}.mdl','rb').read(); N,st=struct.unpack('<2I',d[:8]); t=np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(st,-1); r=np.cumsum(t,axis=1,dtype=np.uint8).T.tobytes()
    nl,rad=struct.unpack('<if',r[:8]); o=8+12+12
    for l in range(nl):
        nv,ni=struct.unpack('<2i',r[o:o+8]); o+=8; v=np.frombuffer(r[o:o+nv*32],np.uint8).reshape(nv,32); p=v[:,:12].copy().view(np.float32); o+=nv*32+ni*4
        if l==0: print(n,'nl',nl,'tris',ni//3,p.min(0).round(2),p.max(0).round(2),'mats',np.unique(v[:,27]))
