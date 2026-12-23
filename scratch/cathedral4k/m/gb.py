import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db/assets/world/ground.bin','rb').read(); p=4; n=struct.unpack_from('<i',d,0)[0]; G={}
for k in range(n):
    L=d[p]; nm=d[p+1:p+1+L].decode(); p+=1+L; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
if __name__=='__main__':
    import cv2
    s=6; x0,y0,x1,y1=138,-600,400,-350; im=np.zeros((int((y1-y0)*s),int((x1-x0)*s),3),np.uint8); rng=np.random.RandomState(3); leg=[]
    for nm,T in G.items():
        if not len(T): continue
        c=T.mean(1); q=(c[:,0]>x0-9)&(c[:,0]<x1+9)&(c[:,1]>y0-9)&(c[:,1]<y1+9)
        if not q.any(): continue
        col=tuple(int(v) for v in rng.randint(60,255,3)); leg.append((nm,col)); u=T[q,1]-T[q,0]; v=T[q,2]-T[q,0]; A=.5*np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]).sum(); print(nm,q.sum(),'%.0f'%A)
        for t in T[q]: cv2.fillPoly(im,[np.int32([[(a[0]-x0)*s,(y1-a[1])*s] for a in t])],col)
    for k,(nm,col) in enumerate(leg): cv2.putText(im,nm,(10,20+k*18),0,.5,col,2)
    cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/cathedral4k/m/gb.png',im)
