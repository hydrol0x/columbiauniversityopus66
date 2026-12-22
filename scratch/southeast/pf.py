# pf.py x0 y0 x1 y1 axis step zmax : compact profile p10/p50/p90 below zmax
import sys,numpy as np
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/southeast/pts.npy',mmap_mode='r')
def pf(x0,y0,x1,y1,ax,st,zm=43):
    m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,3]!=7)&(A[:,2]<zm); P=np.array(A[m]); k=0 if ax=='x' else 1; lo,hi=((x0,x1),(y0,y1))[k]; r=[]
    for a in np.arange(lo,hi-1e-6,st):
        q=P[(P[:,k]>=a)&(P[:,k]<a+st)][:,2]
        if len(q)>1: r.append('%.2f:%.2f/%.2f/%.2f'%(a+st/2,*np.percentile(q,[10,50,90])))
    print('%s..%s'%((x0,y0),(x1,y1)),' '.join(r))
if __name__=='__main__':
    for l in sys.stdin:
        a=l.split('#')[0].split()
        if not a: continue
        if '#' in l: print('##',l.split('#')[1].strip())
        pf(*map(float,a[:4]),a[4],float(a[5]),*(map(float,a[6:7])))
