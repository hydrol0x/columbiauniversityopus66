import sys,struct,zlib,numpy as np
for p in sys.argv[1:]:
    b=open(p,'rb').read(); n,s=struct.unpack('<II',b[:8]); d=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(32,-1).T; raw=np.cumsum(d.astype(np.uint32),0).astype(np.uint8).tobytes()[:n]
    nl=struct.unpack('<i',raw[:4])[0]; o=32; out=[]
    for i in range(nl):
        nv,ni=struct.unpack('<ii',raw[o:o+8]); o+=8; v=np.frombuffer(raw[o:o+nv*32],np.dtype([("p","<f4",3),("n","<u4"),("uv","<f4",2),("c","u1",3),("m","u1"),("e","u1",4)])); o+=nv*32; I=np.frombuffer(raw[o:o+ni*4],np.uint32).reshape(-1,3); o+=ni*4
        P=v['p'][I]; N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(N,axis=1); y=N[:,1]/np.maximum(ar,1e-12); out.append('front %.3f back %.3f m2'%(ar[y<-.3].sum()/2,ar[y>.3].sum()/2))
    print(p.split('/')[-1],out)
