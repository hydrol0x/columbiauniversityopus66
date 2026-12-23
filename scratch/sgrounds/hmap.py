import sys,numpy as np,cv2
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/sgrounds/pts.npy')
def hm(x0,y0,x1,y1,c=.4,lo=None,hi=60,pc=50):
    q=P[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]<hi)]
    print('x      '+' '.join(f'{x:5.1f}' for x in np.arange(x0+c/2,x1,c)))
    for y in np.arange(y1-c/2,y0,-c):
        r=[]
        for x in np.arange(x0+c/2,x1,c):
            t=q[(abs(q[:,0]-x)<c/2)&(abs(q[:,1]-y)<c/2)][:,2]; r.append(f'{np.percentile(t,pc)-40:5.2f}' if len(t) else '  .  ')
        print(f'{y:7.1f}',' '.join(r))
a=[float(v) for v in sys.argv[1:]]; hm(*a[:4],*(a[4:5] or [.5]),hi=a[5] if len(a)>5 else 44)
