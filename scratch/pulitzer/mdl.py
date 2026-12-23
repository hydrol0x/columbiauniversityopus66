import zlib,struct,numpy as np,sys
def load(f):
    raw=open(f,'rb').read(); n,st=struct.unpack('<II',raw[:8]); a=np.frombuffer(zlib.decompress(raw[8:]),np.uint8); m=-(-n//st); 
    a=a.reshape(st,-1).T.copy(); a=np.cumsum(a,0,dtype=np.uint8) ; return a.tobytes()[:n]
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=load(f); h=struct.unpack('<iffffiii',b[:32]); p=32
        for l in range(h[0]):
            nv,ni=struct.unpack('<ii',b[p:p+8]); p+=8; v=np.frombuffer(b[p:p+nv*32],np.uint8).reshape(nv,32); p+=nv*32; i=np.frombuffer(b[p:p+ni*4],np.int32).reshape(-1,3); p+=ni*4
            P=v[:,:12].copy().view(np.float32).reshape(-1,3); mat=v[:,27]; key=np.round(P*2000).astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); par=np.arange(w.max()+1)
            def find(x):
                while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                return x
            for t in i: a0=find(w[t[0]]); 
            for t in i:
                a0=find(w[t[0]])
                for q in t[1:]: par[find(w[q])]=a0; a0=find(a0)
            c=np.array([find(w[t[0]]) for t in i]); A,B,C=P[i[:,0]],P[i[:,1]],P[i[:,2]]; bad=0;tot=0;out=[]
            for k in np.unique(c):
                s=c==k; o=P[i[s]].reshape(-1,3).mean(0); vol=np.einsum('ij,ij->i',A[s]-o,np.cross(B[s]-o,C[s]-o)).sum()/6; tot+=1
                if vol<0: bad+=1; out.append((int(s.sum()),round(float(vol),5),np.round(o,2).tolist()))
            print(f.split('/')[-1],'lod',l,'tris',len(i),'parts',tot,'inside out',bad,out[:4])
