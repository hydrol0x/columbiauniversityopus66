import sys,cv2
# cr.py OUT FILM FRAME [x y w h] [outw]
o,f,k=sys.argv[1:4]; i=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/refvid/{f}/f_{int(k):04d}.jpg')
a=list(map(int,sys.argv[4:]))
if len(a)>=4: i=i[max(0,a[1]):a[1]+a[3],max(0,a[0]):a[0]+a[2]]
W=a[4] if len(a)==5 else min(1900,i.shape[1])
i=cv2.resize(i,(W,round(i.shape[0]*W/i.shape[1])),interpolation=cv2.INTER_AREA if W<i.shape[1] else cv2.INTER_CUBIC); cv2.imwrite(o,i,[1,90])
