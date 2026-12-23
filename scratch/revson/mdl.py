import zlib,struct,numpy as np,sys,glob,os
def load(n):
    d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/assets/models/%s.mdl'%n,'rb').read(); sz,st=struct.unpack('<II',d[:8]); t=np.frombuffer(zlib.decompress(d[8:]),np.uint8); m=sz//st; raw=np.zeros((m,st),np.uint8)
    for k in range(st): raw[:,k]=np.cumsum(t[k*m:(k+1)*m],dtype=np.uint64).astype(np.uint8)
    r=raw.tobytes(); nl,=struct.unpack_from('<i',r,0); p=4+4+12+12; L=[]
    for l in range(nl):
        nv,ni=struct.unpack_from('<ii',r,p); p+=8; v=np.frombuffer(r,np.uint8,nv*32,p).reshape(-1,32); P=v[:,:12].copy().view('<f4').reshape(-1,3); mat=v[:,27]; p+=nv*32+ni*4; L.append((P,mat,ni//3))
    return L
for n in sys.argv[1:]:
    L=load(n); P,mat,_=L[0]; print(n,'lo',P.min(0).round(2),'hi',P.max(0).round(2),'tris',[l[2] for l in L],'mats',np.unique(mat))
