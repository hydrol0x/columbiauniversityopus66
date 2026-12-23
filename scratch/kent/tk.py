# tk.py OUT scale sec x0 y0 x1 y1 : crop with pixel ticks
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; sc=float(sys.argv[2]); s=sys.argv[3]; x0,y0,x1,y1=[int(v) for v in sys.argv[4:8]]; st=int(sys.argv[8]) if len(sys.argv)>8 else 10
i=cv2.imread(f'{S}/all/f_{int(s)//2+1:04d}.jpg') if s.isdigit() else cv2.imread(s)
i=i[y0:y1,x0:x1]; i=cv2.resize(i,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
if i.mean()<90: i=np.clip(i.astype(float)*1.5,0,255).astype(np.uint8)
m=26; o=cv2.copyMakeBorder(i,m,0,m+8,0,cv2.BORDER_CONSTANT)
for x in range((x0+st-1)//st*st,x1,st):
    X=int((x-x0)*sc)+m+8; cv2.line(o,(X,m-6),(X,m),(255,255,255),1); cv2.putText(o,str(x),(X-12,13),0,.4,(0,255,255),1)
    for y in range((y0+st-1)//st*st,y1,st):
        Y=int((y-y0)*sc)+m; cv2.line(o,(X-3,Y),(X+3,Y),(0,255,255),1); cv2.line(o,(X,Y-3),(X,Y+3),(0,255,255),1)
for y in range((y0+st-1)//st*st,y1,st):
    Y=int((y-y0)*sc)+m; cv2.putText(o,str(y),(0,Y+4),0,.4,(0,255,255),1)
cv2.imwrite(out,o)
