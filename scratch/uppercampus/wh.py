# wall scan: wh.py axis(x|y) c0 c1 a0 a1 zlo zhi bin : z histogram of points in the slab, plus along-wall histogram at strongest z
import sys,numpy as np
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/pts.npy',mmap_mode='r'); ax=0 if sys.argv[1]=='x' else 1; c0,c1,a0,a1,z0,z1,b=map(float,sys.argv[2:9]); m=(A[:,ax]>c0)&(A[:,ax]<c1)&(A[:,1-ax]>a0)&(A[:,1-ax]<a1)&(A[:,2]>z0)&(A[:,2]<z1)&(A[:,3]!=7); P=np.array(A[m])
h,e=np.histogram(P[:,2],np.arange(z0,z1+b,b)); print(len(P)); 
print(' '.join(f'{e[i]:.1f}:{h[i]}' for i in range(len(h)) if h[i]>max(3,1.6*np.median(h))))
