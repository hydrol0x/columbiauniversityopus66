"""mosaic.py OUT W file... : files scaled to width W side by side"""
import cv2,sys,numpy as np
o,w=sys.argv[1],int(sys.argv[2]); a=[]
for f in sys.argv[3:]: i=cv2.imread(f); a.append(cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>w else cv2.INTER_CUBIC))
h=max(i.shape[0] for i in a); cv2.imwrite(o,np.hstack([np.vstack([i,np.zeros((h-i.shape[0],w,3),'u1')]) for i in a]),[1,90])
