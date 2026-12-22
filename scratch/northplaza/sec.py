import numpy as np,sys
q=np.load('/tmp/claude-0/s/948675706019/scratchpad/northplaza/pts.npy')
def grid(x0,x1,dx,y0,y1,dy,p=10,cap=200):
    xs=np.arange(x0,x1+1e-6,dx); ys=np.arange(y1,y0-1e-6,-dy); print('y\\x   '+' '.join('%5.1f'%x for x in xs))
    for y in ys:
        r=[]
        for x in xs:
            m=(abs(q[:,0]-x)<dx/2)&(abs(q[:,1]-y)<dy/2)&(q[:,2]<cap); r.append('%5.2f'%np.percentile(q[m,2],p) if m.sum()>1 else '  .  ')
        print('%6.1f '%y+' '.join(r))
if __name__=='__main__': a=list(map(float,sys.argv[1:])); grid(*a)
