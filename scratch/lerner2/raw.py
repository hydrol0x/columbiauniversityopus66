import cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
# raw.py OUT film sec [x y w h] [outw]
a=sys.argv; i=cv2.imread(f'{S}{a[2]}/f_{int(a[3])//2+1:04d}.jpg')
if len(a)>7: x,y,w,h=map(int,a[4:8]); i=i[y:y+h,x:x+w]
W=int(a[8]) if len(a)>8 else 1900
if i.shape[1]!=W: i=cv2.resize(i,(W,i.shape[0]*W//i.shape[1]),interpolation=cv2.INTER_AREA if i.shape[1]>W else cv2.INTER_CUBIC)
cv2.imwrite(a[1],i,[1,90])
