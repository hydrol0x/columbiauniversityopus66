# cmpc.py R.jpg row name u0 v0 u1 v1 ... : mean sRGB of a box in the frame (left column) and in the render (right column) of an rv.py sheet
import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1])[...,::-1]; W=640; H=360; L=sys.argv[2:]
for q in L:
    r,n,u0,v0,u1,v1=q.split(','); r=int(r); u0,v0,u1,v1=map(int,(u0,v0,u1,v1)); f=a[r*H+v0:r*H+v1,u0:u1].reshape(-1,3).mean(0); g=a[r*H+v0:r*H+v1,2*W+u0:2*W+u1].reshape(-1,3).mean(0); lin=lambda c:(c/255)**2.2
    print('%-14s video %3d %3d %3d   render %3d %3d %3d   ratio lin %.2f %.2f %.2f'%((n,)+tuple(f.astype(int))+tuple(g.astype(int))+tuple(lin(f)/lin(g))))
