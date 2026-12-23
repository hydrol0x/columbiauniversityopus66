# pv.py OUT.jpg model... : straight-on preview with back faces culled (painter's order), light from upper left
import sys,struct,zlib,numpy as np,cv2
def load(p,l=0):
    b=open(p,'rb').read(); n,s=struct.unpack('<II',b[:8]); d=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(32,-1).T; raw=np.cumsum(d.astype(np.uint32),0).astype(np.uint8).tobytes()[:n]
    nl=struct.unpack('<i',raw[:4])[0]; o=32
    for i in range(nl):
        nv,ni=struct.unpack('<ii',raw[o:o+8]); o+=8; v=np.frombuffer(raw[o:o+nv*32],np.dtype([("p","<f4",3),("n","<u4"),("uv","<f4",2),("c","u1",3),("m","u1"),("e","u1",4)])); o+=nv*32; I=np.frombuffer(raw[o:o+ni*4],np.uint32).reshape(-1,3); o+=ni*4
        if i==l: return v,I
out=[]
for a in sys.argv[2:]:
    p,_,l=a.partition(':'); v,I=load(f'assets/models/{p}.mdl',int(l or 0)); P=v['p'][I]; N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); L=np.linalg.norm(N,axis=1); k=(L>1e-12)&(N[:,1]<0); P=P[k]; N=N[k]/L[k][:,None]; C=v['c'][I[k][:,0]].astype(float)
    lo=P.reshape(-1,3).min(0); hi=P.reshape(-1,3).max(0); S=900/max(hi[0]-lo[0],hi[2]-lo[2]); im=np.zeros((int((hi[2]-lo[2])*S)+20,int((hi[0]-lo[0])*S)+20,3),np.uint8); im[:]=(70,50,40)
    sh=np.clip(N@np.array([-.45,-.6,.66]),0,1)*.75+.25; o=np.argsort(-P[:,:,1].mean(1))
    for i in o: cv2.fillPoly(im,[np.int32(np.c_[(P[i,:,0]-lo[0])*S+10,(hi[2]-P[i,:,2])*S+10]*16)],(C[i][::-1]*sh[i]).tolist(),shift=4)
    out.append(im)
h=max(i.shape[0] for i in out); cv2.imwrite(sys.argv[1],np.hstack([np.vstack([i,np.zeros((h-i.shape[0],i.shape[1],3),np.uint8)]) for i in out]))
