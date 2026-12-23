import numpy as np
from scipy.ndimage import label
A=np.array(np.load('/tmp/claude-0/s/948675706019/scratchpad/uppercampus/pts.npy',mmap_mode='r')); m=(A[:,3]!=7)&(A[:,2]>44)&(A[:,1]>40)&(A[:,1]<201)&(A[:,0]>-120)&(A[:,0]<120); P=A[m]
c=.4; i=((P[:,1]-40)/c).astype(int); j=((P[:,0]+120)/c).astype(int); H,W=i.max()+1,j.max()+1
g=np.full((H,W),1e9); np.minimum.at(g,(i,j),P[:,2]); from scipy.ndimage import minimum_filter,percentile_filter
G=percentile_filter(np.where(g>1e8,60,g),20,size=9)
h=P[:,2]-G[i,j]; s=(h>1.6)&(h<14); O=np.zeros((H,W),int); np.add.at(O,(i[s],j[s]),1); L,n=label(O>0,np.ones((3,3)))
for k in range(1,n+1):
    a=np.argwhere(L==k)
    if len(a)>9: continue
    q=s&(L[i,j]==k); p=P[q]; 
    if len(p)<3: continue
    hh=h[q]; print('%.2f %.2f n%d cells%d base %.2f h %.2f..%.2f'%(np.median(p[:,0]),np.median(p[:,1]),len(p),len(a),np.median(G[i[q],j[q]]),hh.min(),hh.max()))
