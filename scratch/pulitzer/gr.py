import cv2,sys
from cmp import frame
def grid(s,b,k,o,step=10):
    im=frame(s,55.5); x0,y0,x1,y1=b; c=im[2*y0:2*y1,2*x0:2*x1]; c=cv2.resize(c,None,fx=k/2,fy=k/2,interpolation=cv2.INTER_LANCZOS4)
    for u in range((x0+step-1)//step*step,x1,step): x=int((u-x0)*k); cv2.line(c,(x,0),(x,c.shape[0]),(0,255,255),1); cv2.putText(c,str(u),(x+2,11),0,.42,(0,0,255),1)
    for v in range((y0+step-1)//step*step,y1,step): y=int((v-y0)*k); cv2.line(c,(0,y),(c.shape[1],y),(90,200,90),1); cv2.putText(c,str(v),(2,y+11),0,.42,(0,0,255),1)
    cv2.imwrite(o,c)
if __name__=='__main__': a=sys.argv; grid(int(a[2]),tuple(int(v) for v in a[3:7]),float(a[7]),a[1])
