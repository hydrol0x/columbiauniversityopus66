# crop.py IN OUT row,col,xframe,xrender,y ... : enlarged [frame | render] crops of a cmp sheet (640x360 cells)
import cv2,numpy as np,sys
a=cv2.imread(sys.argv[1]); rows=[]; w,h=320,200
for q in sys.argv[3:]:
    r,col,x1,x2,y=map(int,q.split(',')); c=lambda x:a[r*360+y:r*360+y+h, col*1280+x:col*1280+x+w]; rows.append(cv2.resize(np.hstack([c(x1),c(640+x2)]),None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC))
cv2.imwrite(sys.argv[2],np.vstack(rows),[1,92])
