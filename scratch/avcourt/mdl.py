import zlib,struct,numpy as np,sys
def load(n):
    d=open(f'assets/models/{n}.mdl','rb').read(); L,st=struct.unpack('<II',d[:8]); a=np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(st,-1); r=np.cumsum(a,axis=1,dtype=np.uint8).T.tobytes()[:L]; return r
if __name__=='__main__':
    for n in sys.argv[1:]:
        r=load(n); H=struct.unpack('<if3f3i',r[:32]); p=32; nv,ni=struct.unpack('<2i',r[p:p+8]); p+=8; V=np.frombuffer(r[p:p+nv*32],dtype=np.dtype([('p','<3f4'),('n','<u4'),('uv','<2f4'),('c','3u1'),('mat','u1'),('ex','4u1')]))
        print(n,H,nv,ni,'mats',np.unique(V['mat']),'ex',V['ex'].min(0),V['ex'].max(0),'c pct',[np.percentile(V['c'][:,0],q).astype(int) for q in (0,5,25,50,75,95)])
        if n=='fw_garland':
            q=np.abs(V['p'][:,1]+.035)<.002; print(q.sum(),V[q][:8])
