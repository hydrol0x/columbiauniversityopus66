import struct,numpy as np,cv2
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9d2152e9459de8b9/assets/world/ground.bin'
d=open(R,'rb').read(); p=0; n,=struct.unpack_from('<i',d,p); p+=4; G={}
for k in range(n):
    L=d[p]; p+=1
    s=d[p:p+L].decode(); p+=L; t,=struct.unpack_from('<i',d,p); p+=4; G[s]=np.frombuffer(d,'<f4',t*9,p).reshape(t,3,3); p+=t*36
print({k:len(v) for k,v in G.items()})
# plan 2 cm round Low: which surfaces cover what
X0,Y0,W=-40,-40,4000; m=np.zeros((W,W),np.uint8); names=list(G)
for i,k in enumerate(names):
    T=G[k]; c=T.mean(1); T=T[(abs(c[:,0])<48)&(abs(c[:,1])<48)]
    if len(T): cv2.fillPoly(m,[np.round((t[:,:2]-[X0,Y0])/.02*16).astype(np.int32) for t in T],i+1,shift=4) if False else [cv2.fillConvexPoly(m,np.round((t[:,:2]-[X0,Y0])/.02*16).astype(np.int32),i+1,shift=4) for t in T]
for y in (-25,-15,0,15,25):
    for sg in(-1,1):
        xs=np.arange(28.5,37,.02)*sg; v=m[int((y-Y0)/.02),((xs-X0)/.02).astype(int)]; o=[];s=0
        for i in range(1,len(v)+1):
            if i==len(v) or v[i]!=v[s]: o.append((names[v[s]-1] if v[s] else '-',round(xs[s],2),round(xs[i-1],2))); s=i
        print(y,sg,o)
np.save('/tmp/claude-0/s/948675706019/scratchpad/low4k/plan.npy',m); open('/tmp/claude-0/s/948675706019/scratchpad/low4k/names.txt','w').write('\n'.join(names))
