import sys,struct,zlib,numpy as np
for n in sys.argv[1:]:
    b=open(f'assets/models/{n}.mdl','rb').read(); N,k=struct.unpack('<II',b[:8]); a=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(k,-1).T; r=np.cumsum(a.astype(np.uint8),axis=0,dtype=np.uint8).tobytes()[:N]
    nl,rad,d0,d1,d2,c,s,_=struct.unpack('<iffffiii',r[:32]); p=32; out=[]
    for l in range(nl):
        nv,ni=struct.unpack('<ii',r[p:p+8]); p+=8; v=np.frombuffer(r,np.dtype([("p","<f4",3),("r","u1",20)]),nv,p)["p"]; m=np.frombuffer(r,np.dtype([("q","u1",27),("m","u1"),("e","u1",4)]),nv,p); p+=nv*32+ni*4; out.append((ni//3,v.min(0).round(2).tolist(),v.max(0).round(2).tolist(),sorted(set(m['m'].tolist()))))
    print(n,'dist',d0,d1,d2,'col',c); [print('  ',*o) for o in out[:1]]; print('   lods',[o[0] for o in out])
