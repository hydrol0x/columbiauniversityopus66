import struct,zlib,numpy as np,sys
def load(p):
    d=open(p,'rb').read(); n,r=struct.unpack('<II',d[:8]); raw=zlib.decompress(d[8:]); a=np.frombuffer(raw,np.uint8).reshape(32,-1).T; a=np.cumsum(a,0,dtype=np.uint8).tobytes()[:n]
    nl,rad,d0,d1,d2,c,g=struct.unpack('<iffffii',a[:28]); o=32; L=[]
    for l in range(nl):
        nv,ni=struct.unpack('<ii',a[o:o+8]); o+=8; v=np.frombuffer(a[o:o+nv*32],np.uint8).reshape(nv,32); P=np.frombuffer(v[:,:12].tobytes(),np.float32).reshape(-1,3); o+=nv*32; I=np.frombuffer(a[o:o+ni*4],np.uint32).reshape(-1,3); o+=ni*4; L.append((P,I,v))
    return L
if __name__=='__main__':
    for p in sys.argv[1:]:
        for P,I,v in load(p):
            T=P[I]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; c=T.mean(1); q=(c[:,2]>1.42)
            for nm,m in (('head',q&(c[:,1]<-.6)),('body',q&(c[:,1]>0))): s=np.sqrt(ar[m]); print(p.split('/')[-1],len(I),nm,m.sum(),'area %.2f'%ar[m].sum(),'edge mm pct10/50/90/max',np.round(np.percentile(s,(10,50,90,100))*1000,1))
