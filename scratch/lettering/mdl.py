import sys,zlib,struct,numpy as np,glob,os
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a26177879233e5b15/assets/models/'
mats=None
src=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a26177879233e5b15/src/world.h').read(); import re
b=src[src.index('enum Mat'):]; b=b[b.index('{')+1:b.index('};')]; b=re.sub(r'//[^\n]*','',b); N=[];v=0;D={}
for t in b.split(','):
    t=t.strip()
    if not t: continue
    if '=' in t: a,c=[x.strip() for x in t.split('=')]; v=D[c]; t=a
    D[t]=v; v+=1
I={v:k for k,v in D.items()}
def load(n):
    d=open(R+n+'.mdl','rb').read(); raw,st=struct.unpack('<II',d[:8]); t=np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(st,-1); r=np.cumsum(t,1,dtype=np.uint8).T.tobytes(); p=0
    nl,rad=struct.unpack_from('<if',r,0); dist=struct.unpack_from('<3f',r,8); c,s,_=struct.unpack_from('<3i',r,20); p=32; L=[]
    for l in range(nl):
        nv,ni=struct.unpack_from('<ii',r,p); p+=8; V=np.frombuffer(r,np.uint8,nv*32,p).reshape(-1,32); p+=nv*32; ix=np.frombuffer(r,np.uint32,ni,p); p+=ni*4; L.append((V,ix))
    return nl,dist,L
if __name__=='__main__':
    for pat in sys.argv[1:]:
        for f in sorted(glob.glob(R+pat+'.mdl')):
            n=os.path.basename(f)[:-4]; nl,dist,L=load(n); V,ix=L[0]; P=V[:,:12].copy().view(np.float32).reshape(-1,3); 
            print(n,nl,[round(x) for x in dist],'tris',[len(i)//3 for _,i in L],'min',np.round(P.min(0),3),'max',np.round(P.max(0),3),end=' ')
            print(len(V[0]))
