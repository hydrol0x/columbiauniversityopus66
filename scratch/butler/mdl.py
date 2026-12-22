import sys,struct,zlib,numpy as np
def load(p):
    b=open(p,'rb').read(); n,s=struct.unpack('<II',b[:8]); d=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(32,-1).T; raw=np.cumsum(d.astype(np.uint32),0).astype(np.uint8).tobytes()[:n]
    nl,rad,d0,d1,d2,col,sh,_=struct.unpack('<iffffiii',raw[:32]); o=32; L=[]
    for i in range(nl):
        nv,ni=struct.unpack('<ii',raw[o:o+8]); o+=8; v=np.frombuffer(raw[o:o+nv*32],np.dtype([("p","<f4",3),("n","<u4"),("uv","<f4",2),("c","u1",3),("m","u1"),("e","u1",4)])); o+=nv*32; o+=ni*4; L.append((v,ni//3))
    return nl,(d0,d1,d2),L
for p in sys.argv[1:]:
    nl,d,L=load(p); P=L[0][0]['p']; print(p.split('/')[-1],[l[1] for l in L],np.round(d,0),np.round(P.min(0),2),np.round(P.max(0),2),sorted(set(L[0][0]['m'].tolist())))
