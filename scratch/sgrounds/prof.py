import numpy as np
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/sgrounds/pts.npy')
def prof(n,x0,x1,y0,y1,ax,st=.2,zc=44,pc=(50,90)):
    p=P[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]<zc)]
    a,b=((x0,x1),(y0,y1))[ax]; out=[]
    for c in np.arange(a+st/2,b,st):
        q=p[abs(p[:,ax]-c)<st/2][:,2]
        out.append(f'{c:.1f}:'+('/'.join(f'{v:.2f}' for v in np.percentile(q,pc)) if len(q)>2 else '-'))
    print(n,' '.join(out))
