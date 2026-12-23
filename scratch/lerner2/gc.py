# gc.py OUT film sec x y w h [scale] : undistorted crop with coordinate ticks (full 3840 px coordinates)
from ov import *
a=sys.argv; f,s=a[2],a[3]; x,y,w,h=map(int,a[4:8]); k=float(a[8]) if len(a)>8 else 1900/w
i=film(f,s); c=i[max(0,y):y+h,max(0,x):x+w]; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA)
st=50 if w<=1000 else 100 if w<=2000 else 200
for g in range((x//st+1)*st,x+w,st): X=int((g-x)*k); cv2.line(c,(X,0),(X,14 if g%(2*st) else 26),(0,255,255),2); cv2.line(c,(X,c.shape[0]-14),(X,c.shape[0]),(0,255,255),2); (g%(2*st)==0) and [cv2.putText(c,str(g),(X+4,24),0,.6,(0,0,0),4),cv2.putText(c,str(g),(X+4,24),0,.6,(0,255,255),2)]
for g in range((y//st+1)*st,y+h,st): Y=int((g-y)*k); cv2.line(c,(0,Y),(14 if g%(2*st) else 26,Y),(0,255,255),2); cv2.line(c,(c.shape[1]-14,Y),(c.shape[1],Y),(0,255,255),2); (g%(2*st)==0) and [cv2.putText(c,str(g),(28,Y+6),0,.6,(0,0,0),4),cv2.putText(c,str(g),(28,Y+6),0,.6,(0,255,255),2)]
cv2.imwrite(a[1],c,[1,92])
