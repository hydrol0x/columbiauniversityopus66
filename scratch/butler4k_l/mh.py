# mh.py MODEL LOD: missing-face check of one model, enlarged so that it fills the finder's view
import zlib,struct,numpy as np,sys,subprocess,os,cv2,glob
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/assets/models/'
def rd(p):
    b=open(p,'rb').read(); n,st=struct.unpack_from('<II',b,0); z=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(st,-1); return np.cumsum(z.astype(np.uint32),1).astype(np.uint8).T.tobytes()
def tris(m,l):
    r=rd(R+m+'.mdl'); nl=struct.unpack_from('<i',r,0)[0]; o=32; l=min(l,nl-1)
    for k in range(l+1): nv,ni=struct.unpack_from('<ii',r,o); o+=8; V=np.frombuffer(r[o:o+nv*32],np.uint8).reshape(-1,32); o+=nv*32; I=np.frombuffer(r[o:o+4*ni],np.uint32).reshape(-1,3); o+=4*ni
    return np.frombuffer(V[:,:12].tobytes(),np.float32).reshape(-1,3)[I]
for m in sys.argv[2:]:
    T=tris(m,int(sys.argv[1])); lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); T=(T-(lo+hi)/2)*(60/np.linalg.norm(hi-lo))+[-.4,-232,75]; T=T-[0,0,20]; d=np.concatenate([T.reshape(-1,9).astype(np.float32),np.full((len(T),1),1000,np.float32)],1); d.tofile('/tmp/mh.bin'); os.makedirs('hm',exist_ok=True)
    o=subprocess.run(['./holes','/tmp/mh.bin','hm','.12'],capture_output=True,text=True).stdout; L=[l for l in o.split('\n') if '==' in l]; b=[(float(l.split('bad')[1].split()[0]),l) for l in L]; A=[]
    for k in range(26): i=cv2.imread('hm/h_%02d.ppm'%k); A.append(((i.max(2)!=i.min(2)).sum()/max(1,(i[...,0]!=40).sum())))
    print(m,' '.join('%.1f'%(100*a) for a in A)); w=[k for k in np.argsort(A)[::-1][:3]]; cv2.imwrite(f'hm/{m}.jpg',np.hstack([cv2.imread('hm/h_%02d.ppm'%k)[100:650,200:720] for k in w])); print('   worst views',[(int(k)) for k in w])
