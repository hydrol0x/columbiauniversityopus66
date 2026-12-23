import cv2,numpy as np
a=cv2.imread('a.jpg'); o=[]
for i,(x0,y0,x1,y1) in enumerate(((210,150,680,620),(210,200,680,670))):
    k=i*900; f=a[y0:y1,k+x0:k+x1]; g=a[900+y0:900+y1,k+x0:k+x1]; o.append(np.hstack([cv2.resize(t,(900,900),interpolation=cv2.INTER_CUBIC) for t in (f,g)]))
cv2.imwrite('fz.jpg',np.hstack(o),[1,90])
