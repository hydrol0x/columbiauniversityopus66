import struct,zlib,numpy as np,cv2,sys
D='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3012a63aedbac5f7/assets/models/'
def load(n):
    d=open(D+n+'.mdl','rb').read(); L,S=struct.unpack('<II',d[:8]); a=np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(S,-1).T; a=np.cumsum(a.astype(np.int64),0).astype(np.uint8).tobytes(); o=32; nv,ni=struct.unpack('<ii',a[o:o+8]); o+=8
    v=np.frombuffer(a[o:o+nv*32],np.dtype([("p","<f4",3),("n","<u4"),("uv","<f4",2),("c","u1",3),("m","u1"),("e","u1",4)])); i=np.frombuffer(a[o+nv*32:o+nv*32+ni*4],'<u4').reshape(-1,3); return v,i
if __name__=="__main__":
  for n in ('txt_dg_miller','txt_dg_dodge','txt_dg_arts'):
      v,i=load(n); P=v['p'][i]; c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); print(n,len(i),'y',np.unique(np.round(P[...,1],4)),'front',(c[:,1]<-1e-9).sum(),'area front',-c[c[:,1]<0,1].sum()/2,'back',c[c[:,1]>0,1].sum()/2, 'x',P[...,0].min(),P[...,0].max())
      F=500; im=np.zeros((140,int((P[...,0].max()-P[...,0].min())*F)+20),np.uint8)
      fr=(c[:,1]<0)&(P[...,1].max(1)<P[...,1].min()+1e-4)
      for t in P[fr]: cv2.fillPoly(im,[np.round(np.stack([(t[:,0]-P[...,0].min())*F+10,70-t[:,2]*F],1)).astype(np.int32)],255)
      cv2.imwrite(n+'.png',im)
  