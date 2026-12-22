# grid.py OUT FILM SEC U V W : crop of a 4K frame, W px wide (16:9), enlarged to 1920 wide with labelled pixel grid
import cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
o,f,s,u,v,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),*map(int,sys.argv[4:7]); i=cv2.imread(f'{S}{f}/f_{s//2+1:04d}.jpg'); h=w*9//16; x=min(max(0,u-w//2),i.shape[1]-w); y=min(max(0,v-h//2),i.shape[0]-h); c=cv2.resize(i[y:y+h,x:x+w],(1920,1080),interpolation=cv2.INTER_AREA); k=1920/w; st=200 if w>2500 else 100 if w>1200 else 50
for g in range((x//st+1)*st,x+w,st): X=int((g-x)*k); cv2.line(c,(X,0),(X,1080),(0,255,255),1); cv2.putText(c,str(g),(X+2,12),0,.42,(0,0,255),1)
for g in range((y//st+1)*st,y+h,st): Y=int((g-y)*k); cv2.line(c,(0,Y),(1920,Y),(0,255,255),1); cv2.putText(c,str(g),(2,Y-2),0,.42,(0,0,255),1)
cv2.imwrite(o,c,[1,92])
