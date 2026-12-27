"""python3 car_shade.py assets/models/car_sedan.mdl [out.mdl]      after car_export.py: takes smears of shade off the paint
How open a place is stands in the corners only (ex[2]). A corner beside a door handle is dark, and where the skin round it is made of large triangles this dark ran a hand's length over the door.
A corner of the paint may be darker than its neighbours only as far as the triangles round it are small."""
import sys,struct,zlib,numpy as np
SMALL,LARGE=.02,.07      # metres: edges up to here keep their shade; from here on a corner takes the light of its neighbours
def load(path):
    b=open(path,'rb').read(); n,s=struct.unpack('<II',b[:8]); d=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(s,-1).T; return np.cumsum(d,0,dtype=np.uint8).tobytes()[:n],s
def store(path,raw,stride): raw+=b'\0'*(-len(raw)%stride); a=np.frombuffer(raw,np.uint8).reshape(-1,stride); d=np.diff(a.astype(np.int16),axis=0,prepend=np.zeros((1,stride),np.int16)).astype(np.uint8); open(path,'wb').write(struct.pack('<II',len(raw),stride)+zlib.compress(d.T.tobytes(),9))
def lift(v,i,paint=37):
    T=i.reshape(-1,3); P=v['p']; ao=v['ex'][:,2].astype(float); T=T[(v['mat'][T]==paint).all(1)]
    if not len(T): return 0
    _,w=np.unique(np.concatenate([np.round(P*2000).astype(np.int64),v['n'][:,None].astype(np.int64)>>4],1),axis=0,return_inverse=True); w=w.reshape(-1); m=w.max()+1; a=np.full(m,255.); np.minimum.at(a,w,ao); was=a.copy()
    A,B=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]).T; L=np.linalg.norm(P[A]-P[B],axis=1); A,B=w[A],w[B]; A,B,L=np.r_[A,B],np.r_[B,A],np.r_[L,L]; k=np.clip((L-SMALL)/(LARGE-SMALL),0,1)
    for _ in range(3):
        s=np.zeros(m); q=np.zeros(m); np.add.at(s,A,k*L*a[B]); np.add.at(q,A,k*L); near=np.where(q>0,s/np.maximum(q,1e-9),0); big=np.zeros(m); np.maximum.at(big,A,k); a=np.maximum(a,a+(near-a)*big)
    p=v['mat']==paint; new=np.where(p,ao+np.maximum(0,a-was)[w],ao); v['ex'][:,2]=np.clip(np.round(new),0,255); return int((np.abs(new-ao)>6).sum())
if __name__=='__main__':
    raw,stride=load(sys.argv[1]); raw=bytearray(raw); V=np.dtype([('p','<f4',3),('n','<u4'),('uv','<f4',2),('c','u1',3),('mat','u1'),('ex','u1',4)]); assert V.itemsize==32; n=struct.unpack_from('<i',raw,0)[0]; o=32
    for l in range(n):
        nv,ni=struct.unpack_from('<ii',raw,o); o+=8; v=np.frombuffer(raw,V,nv,o).copy(); i=np.frombuffer(raw,'<u4',ni,o+32*nv); print('version',l,'corners',nv,'lifted',lift(v,i)); raw[o:o+32*nv]=v.tobytes(); o+=32*nv+4*ni
    store(sys.argv[-1],bytes(raw),stride)
