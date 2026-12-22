import numpy as np,os,sys
P=np.load(os.environ['O']+'/pts.npy'); x0,x1,y0,y1,s=map(float,sys.argv[1:6]); zmax=float(sys.argv[6]) if len(sys.argv)>6 else 60
xs=np.arange(x0,x1,s); print('y\\x   '+' '.join('%6.1f'%(x+s/2) for x in xs))
for y in np.arange(y1-s,y0-1e-6,-s):
    r=[]
    for x in xs:
        m=(P[:,0]>=x)&(P[:,0]<x+s)&(P[:,1]>=y)&(P[:,1]<y+s)&(P[:,2]<zmax); z=P[m,2]; r.append('%6.2f'%np.median(z) if len(z) else '   .  ')
    print('%6.1f'%(y+s/2),' '.join(r))
