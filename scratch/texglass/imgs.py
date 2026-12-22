import cv2,numpy as np,sys
o,W=sys.argv[1],int(sys.argv[2]); R=[]
for f in sys.argv[3:]:
    a=cv2.imread(f); R.append(cv2.resize(a,(W,int(a.shape[0]*W/a.shape[1])),interpolation=cv2.INTER_AREA))
cv2.imwrite(o,np.vstack(R),[1,92])
