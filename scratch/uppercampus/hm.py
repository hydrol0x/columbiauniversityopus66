import numpy as np,sys
x0,x1,y0,y1=map(float,sys.argv[1:5]); st=float(sys.argv[5]) if len(sys.argv)>5 else .5
A=np.load('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/pts.npy',mmap_mode='r'); m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,3]!=7); P=np.array(A[m]); print(len(P))
H={}
for x,y,z in P[:,:3]: H.setdefault((int(np.floor((x-x0)/st)),int(np.floor((y-y0)/st))),[]).append(z)
nx,ny=int((x1-x0)/st),int((y1-y0)/st); print('      '+' '.join('%4.0f'%(x0+i*st) for i in range(nx)))
for j in range(ny-1,-1,-1): print('%5.1f'%(y0+j*st),' '.join('%4s'%('%.1f'%(np.max(H[(i,j)])) if (i,j) in H else '.') for i in range(nx)))
