# z.py OUT IMG x y w h scale : crop with coordinate ticks
import sys,cv2
o,i=sys.argv[1:3]; x,y,w,h=map(int,sys.argv[3:7]); k=float(sys.argv[7]); im=cv2.imread(i)[y:y+h,x:x+w]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA)
st=100 if w>700 else 50 if w>300 else 20
for u in range((x+st-1)//st*st,x+w,st): cv2.line(im,(int((u-x)*k),0),(int((u-x)*k),im.shape[0] if u%(5*st)==0 else 14),(0,255,255),1); cv2.putText(im,str(u),(int((u-x)*k)+2,12),0,.42,(0,255,255),1)
for v in range((y+st-1)//st*st,y+h,st): cv2.line(im,(0,int((v-y)*k)),(im.shape[1] if v%(5*st)==0 else 14,int((v-y)*k)),(0,255,255),1); cv2.putText(im,str(v),(2,int((v-y)*k)-2),0,.42,(0,255,255),1)
cv2.imwrite(o,im,[1,93])
