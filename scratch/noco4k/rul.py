from g import *
def rul(o,q,x0,y0,w,h,s=1.0,step=100):
    i=img(q)[y0:y0+h,x0:x0+w]; i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for u in range((x0//step+1)*step,x0+w,step): X=int((u-x0)*s); cv2.line(i,(X,0),(X,i.shape[0]),(0,255,255),1); cv2.putText(i,str(u),(X+2,14),0,.5,(0,0,255),1,cv2.LINE_AA)
    for u in range((y0//step+1)*step,y0+h,step): Y=int((u-y0)*s); cv2.line(i,(0,Y),(i.shape[1],Y),(0,255,255),1); cv2.putText(i,str(u),(2,Y-3),0,.5,(0,0,255),1,cv2.LINE_AA)
    cv2.imwrite(o,i,[1,93])
if __name__=='__main__':
    a=sys.argv; rul(a[1],a[2],*map(int,a[3:7]),*(float(t) for t in a[7:8]))
