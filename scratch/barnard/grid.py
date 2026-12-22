import cv2,sys
# grid.py in.png out.jpg x0 y0 x1 y1 scale
a=sys.argv; i=cv2.imread(a[1]); x0,y0,x1,y1=map(int,a[3:7]); s=float(a[7]); c=cv2.resize(i[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
st=50 if s<2.5 else 20
for x in range((x0//st+1)*st,x1,st):
    u=int((x-x0)*s); big=x%(st*2)==0; cv2.line(c,(u,0),(u,14 if big else 7),(0,255,255),1); cv2.line(c,(u,c.shape[0]-(14 if big else 7)),(u,c.shape[0]),(0,255,255),1)
    if big: cv2.putText(c,str(x),(u+2,12),0,.4,(0,255,255),1); cv2.putText(c,str(x),(u+2,c.shape[0]-4),0,.4,(0,255,255),1)
for y in range((y0//st+1)*st,y1,st):
    v=int((y-y0)*s); big=y%(st*2)==0; cv2.line(c,(0,v),(14 if big else 7,v),(0,255,255),1); cv2.line(c,(c.shape[1]-(14 if big else 7),v),(c.shape[1],v),(0,255,255),1)
    if big: cv2.putText(c,str(y),(16,v+4),0,.4,(0,255,255),1); cv2.putText(c,str(y),(c.shape[1]-46,v+4),0,.4,(0,255,255),1)
cv2.imwrite(a[2],c)
