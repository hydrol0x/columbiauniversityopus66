import cv2,sys
# zoom.py OUT SEC x0 y0 x1 y1 scale : crop raw frame with pixel grid
o,s=sys.argv[1],float(sys.argv[2]);x0,y0,x1,y1=map(int,sys.argv[3:7]);k=float(sys.argv[7])
if s==int(s) and int(s)%2==0 and len(sys.argv)<9: im=cv2.imread(f'../all/f_{int(s)//2+1:04d}.jpg')
else:
    c=cv2.VideoCapture('/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4');c.set(cv2.CAP_PROP_POS_MSEC,s*1000);im=c.read()[1]
c=im[y0:y1,x0:x1];c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
st=20
for x in range((x0+st-1)//st*st,x1,st):
    X=int((x-x0)*k);cv2.line(c,(X,0),(X,6 if x%100 else 14),(0,255,255),1);cv2.putText(c,str(x),(X+2,12),0,.4,(0,255,255),1);cv2.line(c,(X,c.shape[0]-6),(X,c.shape[0]),(0,255,255),1)
for y in range((y0+st-1)//st*st,y1,st):
    Y=int((y-y0)*k);cv2.line(c,(0,Y),(6,Y),(0,255,255),1);cv2.putText(c,str(y),(8,Y+4),0,.4,(0,255,255),1);cv2.line(c,(c.shape[1]-6,Y),(c.shape[1],Y),(0,255,255),1)
cv2.imwrite(o,c)
