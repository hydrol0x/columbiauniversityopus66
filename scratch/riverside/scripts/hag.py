import numpy as np
from scipy.ndimage import map_coordinates
A=np.load('raw/pts.npy',mmap_mode='r');Z=np.load('raw/dem05.npy');Zf=np.nan_to_num(Z,nan=0.)
out=[]
for i in range(0,len(A),4000000):
    a=np.array(A[i:i+4000000]);h=a[:,2]-map_coordinates(Zf,[(a[:,1]+720)*2,(a[:,0]+660)*2],order=1,mode='nearest');out.append(h.astype(np.float32))
np.save('raw/hag.npy',np.concatenate(out))
