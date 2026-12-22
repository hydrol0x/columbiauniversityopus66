import cv2,numpy as np,sys
R=[]
for f in sys.argv[2:]:
    a=cv2.imread(f); h=a.shape[0]//3; R.append(np.hstack([a[h:2*h],a[2*h:]]))
w=min(r.shape[1] for r in R); cv2.imwrite(sys.argv[1],np.vstack([cv2.resize(r,(w,int(r.shape[0]*w/r.shape[1]))) for r in R]))
