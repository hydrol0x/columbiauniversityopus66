import numpy as np,sys
q=np.load('/tmp/claude-0/s/948675706019/scratchpad/northplaza/pts.npy')
def prof(ax,c0,c1,a,b,d,cap=60):   # ax: the axis varied; other coordinate in c0..c1
    o=1-ax; m=(q[:,o]>c0)&(q[:,o]<c1)&(q[:,ax]>a)&(q[:,ax]<b)&(q[:,2]<cap); r=q[m]
    for t in np.arange(a,b,d):
        k=(r[:,ax]>=t)&(r[:,ax]<t+d); print('%.2f:%s'%(t+d/2,'%.2f(%d)'%(np.median(r[k,2]),k.sum()) if k.any() else '-'),end=' ')
    print()
if __name__=='__main__': a=list(map(float,sys.argv[1:])); prof(int(a[0]),*a[1:])
