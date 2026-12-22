import numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'
a=np.load(S+'furnald/pts.npy')
def grid(x0,x1,y0,y1,c=.4,zmax=43.2):
    nx,ny=int(round((x1-x0)/c)),int(round((y1-y0)/c)); q=a[(a[:,0]>x0)&(a[:,0]<x1)&(a[:,1]>y0)&(a[:,1]<y1)&(a[:,2]<zmax)&(a[:,2]>39)]
    print('        '+' '.join('%5.1f'%(x0+c*(i+.5)) for i in range(nx)))
    for j in range(ny-1,-1,-1):
        r=[]
        for i in range(nx):
            k=(q[:,0]>x0+c*i)&(q[:,0]<x0+c*(i+1))&(q[:,1]>y0+c*j)&(q[:,1]<y0+c*(j+1)); z=q[k,2]; r.append('%5.2f'%z.max() if len(z) else '  .  ')
        print('%7.1f '%(y0+c*(j+.5))+' '.join(r))
grid(*map(float,sys.argv[1:6]))
