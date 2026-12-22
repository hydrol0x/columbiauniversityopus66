# cc.py R.jpg "row name vu0 vv0 vu1 vv1 ru0 rv0 ru1 rv1"... (coords in the 1.5x pair sheet, 960 wide each, render coords without the 960 offset, v within the row)
import cv2,numpy as np,sys
a=cv2.imread(sys.argv[1])[:,:,::-1].astype(float)
lin=lambda c:np.where(c<=.04045*255,c/255/12.92,((c/255+.055)/1.055)**2.4)
for q in sys.argv[2:]:
    p=q.split(); r=int(p[0]); v=[int((float(x)-(540 if i%2 and int(p[2+(i//4*4)+1])>=540 else 0))/1.5) for i,x in enumerate(p[2:])]
    A=a[r*360+v[1]:r*360+v[3],v[0]:v[2]].reshape(-1,3); b=v[4:] if len(v)>4 else v; B=a[r*360+b[1]:r*360+b[3],1280+b[0]:1280+b[2]].reshape(-1,3)
    ma,mb=np.median(A,0),np.median(B,0); print('%-14s video %s  ours %s  linear ratio %s'%(p[1],ma.astype(int),mb.astype(int),np.round(lin(ma)/np.maximum(lin(mb),1e-4),2)))
