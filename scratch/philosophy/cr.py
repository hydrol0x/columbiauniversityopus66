import sys,cv2,numpy as np
# cr.py SEC x0 y0 x1 y1 zoom out : crop of sharpened still with grid in raw 640x360 pixels
def crop(s,x0,y0,x1,y1,k,out,step=10):
    im=cv2.imread('sr/%s.png'%s); q=im.shape[1]/640; c=im[int(y0*q):int(y1*q),int(x0*q):int(x1*q)]; c=cv2.resize(c,(int((x1-x0)*k),int((y1-y0)*k)),interpolation=cv2.INTER_CUBIC)
    for g in range(int(np.ceil(x0/step))*step,int(x1),step): X=int((g-x0)*k); cv2.line(c,(X,0),(X,c.shape[0]),(0,255,255) if g%50==0 else (0,150,150),1); cv2.putText(c,str(g),(X+2,10),0,.4,(0,255,0),1)
    for g in range(int(np.ceil(y0/step))*step,int(y1),step): Y=int((g-y0)*k); cv2.line(c,(0,Y),(c.shape[1],Y),(0,255,255) if g%50==0 else (0,150,150),1); cv2.putText(c,str(g),(2,Y-2),0,.4,(0,255,0),1)
    cv2.imwrite(out,c)
a=sys.argv; crop(a[1],*map(float,a[2:6]),float(a[6]),a[7],int(a[8]) if len(a)>8 else 10)
