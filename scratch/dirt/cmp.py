import cv2,sys,numpy as np
# cmp.py OUT A B name... : A above B
o,a,b=sys.argv[1:4]; R=[]
for n in sys.argv[4:]:
    x=cv2.imread(f'{a}/{n}.jpg'); y=cv2.imread(f'{b}/{n}.jpg'); d=np.abs(x.astype(int)-y).mean(); print(n,'mean diff %.2f'%d,'mean',x[540:].mean((0,1)).round(1),y[540:].mean((0,1)).round(1))
    R.append(np.hstack([x[380:],np.zeros((700,6,3),np.uint8),y[380:]]))
cv2.imwrite(o,cv2.resize(np.vstack(R),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) if len(R)>1 else R[0],[1,91])
