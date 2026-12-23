import cv2,sys
f,x0,y0,x1,y1,s,out=sys.argv[1],*map(float,sys.argv[2:7]),sys.argv[7]
i=cv2.imread(f);x0,y0,x1,y1=map(int,(x0,y0,x1,y1));c=cv2.resize(i[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
step=100 if s>.6 else 200
if s>=2.5: step=50
for x in range((x0//step+1)*step,x1,step): cv2.line(c,(int((x-x0)*s),0),(int((x-x0)*s),8),(0,0,255),1); cv2.putText(c,str(x),(int((x-x0)*s)-14,20),0,.4,(0,0,255),1)
for y in range((y0//step+1)*step,y1,step): cv2.line(c,(0,int((y-y0)*s)),(8,int((y-y0)*s)),(0,0,255),1); cv2.putText(c,str(y),(10,int((y-y0)*s)+4),0,.4,(0,0,255),1)
cv2.imwrite(out,c)
