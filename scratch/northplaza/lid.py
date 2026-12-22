import numpy as np,cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad'
p=np.load(S+'/uppercampus/pts.npy',mmap_mode='r'); m=(p[:,0]>-105)&(p[:,0]<62)&(p[:,1]>60)&(p[:,1]<205); q=np.array(p[m]); np.save(S+'/northplaza/pts.npy',q); print(q.shape, np.unique(q[:,3],return_counts=True),np.unique(q[:,4],return_counts=True))
