import cv2,sys
def cr(f,x0,y0,x1,y1,s,step=50):
    a=cv2.imread(f) if isinstance(f,str) else f; c=cv2.resize(a[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for i in range((x0+step-1)//step*step,x1,step): q=int((i-x0)*s); cv2.line(c,(q,0),(q,9999),(0,255,255),1); cv2.putText(c,str(i),(q+2,10),0,.4,(0,255,255),1)
    for i in range((y0+step-1)//step*step,y1,step): q=int((i-y0)*s); cv2.line(c,(0,q),(9999,q),(0,255,255),1); cv2.putText(c,str(i),(0,q-2),0,.4,(0,255,255),1)
    return c
if __name__=='__main__':
    o=sys.argv[1]; r=[]
    for k in range(2,len(sys.argv)): f,b,s=sys.argv[k].split(':'); r.append(cr(f,*map(int,b.split(',')),float(s)))
    h=max(q.shape[0] for q in r); r=[cv2.copyMakeBorder(q,0,h-q.shape[0],0,8,cv2.BORDER_CONSTANT) for q in r]; cv2.imwrite(o,cv2.hconcat(r))
