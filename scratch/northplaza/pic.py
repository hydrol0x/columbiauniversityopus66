import numpy as np,sys
q=np.load('/tmp/claude-0/s/948675706019/scratchpad/northplaza/pts.npy')
def pic(x0,x1,y0,y1,c,bins,ch,mx=99):
    w=int(np.ceil((x1-x0)/c)); h=int(np.ceil((y1-y0)/c)); G=[[' ']*w for _ in range(h)]; Z=np.full((h,w),-9.)
    m=(q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)&(q[:,2]<mx)
    for x,y,z in q[m][:,:3]:
        i=min(w-1,int((x-x0)/c)); j=min(h-1,int((y1-y)/c))
        if z>Z[j,i]: Z[j,i]=z; G[j][i]=ch[np.searchsorted(bins,z)]
    print('        '+''.join('|' if abs((x0+i*c)%1)<c/2 or abs((x0+i*c)%1-1)<c/2 else ' ' for i in range(w)),x0,'..',x1,dict(zip(ch,['<%g'%b for b in bins]+['more'])))
    for j,r in enumerate(G): print('%6.2f  '%(y1-(j+.5)*c)+''.join(r))
