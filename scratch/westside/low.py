# low.py OUT SEC U V W : crop of the 640x360 copy enlarged to 1920 with grid in 640-px units
import cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad/all/'
o,s,u,v,w=sys.argv[1],int(sys.argv[2]),*map(int,sys.argv[3:6]); i=cv2.imread(f'{S}f_{s//2+1:04d}.jpg'); h=w*9//16; x=min(max(0,u-w//2),640-w); y=min(max(0,v-h//2),360-h); c=cv2.resize(i[y:y+h,x:x+w],(1920,1080),interpolation=cv2.INTER_CUBIC); k=1920/w
for g in range((x//20+1)*20,x+w,20): X=int((g-x)*k); cv2.line(c,(X,0),(X,1080),(0,255,255),1); cv2.putText(c,str(g),(X+2,12),0,.45,(0,0,255),1)
for g in range((y//20+1)*20,y+h,20): Y=int((g-y)*k); cv2.line(c,(0,Y),(1920,Y),(0,255,255),1); cv2.putText(c,str(g),(2,Y-2),0,.45,(0,0,255),1)
cv2.imwrite(o,c,[1,92])
