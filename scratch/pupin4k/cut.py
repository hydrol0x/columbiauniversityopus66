# cut.py OUT FILM FILE U V W [H] [scale]: raw cut-out of a frame (4K pixels, centre U V)
import sys,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
o,f,n,u,v,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),*map(int,sys.argv[4:7]); h=int(sys.argv[7]) if len(sys.argv)>7 else w*9//16; k=float(sys.argv[8]) if len(sys.argv)>8 else 1
i=cv2.imread(f'{S}{f}/f_{n:04d}.jpg'); x=max(0,min(3840-w,u-w//2)); y=max(0,min(2160-h,v-h//2)); c=i[y:y+h,x:x+w]
if k!=1: c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
print(x,y); cv2.imwrite(o,c)
