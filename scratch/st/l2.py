import cv2,numpy as np
w=2560; o=[]
for n,(x0,y0,x1,y1) in (('434',(960,360,1540,1000)),('440',(1580,420,2400,1080)),('446',(1160,480,2120,1090))):
    a=cv2.imread('L_%s.jpg'%n); o.append(np.hstack([cv2.resize(t[y0:y1,x0:x1],(850,int(850*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_CUBIC) for t in (a[:,:w],a[:,w:])]))
cv2.imwrite('L2.jpg',np.vstack(o))
