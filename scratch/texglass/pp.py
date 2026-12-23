# pp.py CROP.jpg x,y ... : film and ours, linear, mean of 12 px patches (x, y in the left half); BGR file -> RGB numbers
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1]).astype(float)/255; w=i.shape[1]//2; L=np.where(i<.04045,i/12.92,((i+.055)/1.055)**2.4)
for a in sys.argv[2:]:
    x,y=map(int,a.split(',')); f=[L[max(0,y-6):y+6,o+x-6:o+x+6].mean((0,1))[::-1] for o in (0,w)]; print(a,'film',np.round(f[0],3),'ours',np.round(f[1],3),'ratio %.2f'%(f[0].sum()/max(f[1].sum(),1e-4)))
