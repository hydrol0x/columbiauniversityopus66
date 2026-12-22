import sys,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
a=sys.argv[1:]
while a:
    f,s=a[0].split(':'); i=cv2.imread(f'{S}{f}/f_{int(s)//2+1:04d}.jpg'); x0,y0,x1,y1=map(int,a[1:5]); k=float(a[5]); c=cv2.resize(i[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); st=200
    for g in range((x0//st+1)*st,x1,st): x=int((g-x0)*k); cv2.line(c,(x,0),(x,c.shape[0]),(0,255,255),1); cv2.putText(c,str(g),(x+2,12),0,.45,(0,255,0),1)
    for g in range((y0//st+1)*st,y1,st): y=int((g-y0)*k); cv2.line(c,(0,y),(c.shape[1],y),(0,255,255),1); cv2.putText(c,str(g),(2,y-2),0,.45,(0,255,0),1)
    cv2.imwrite(a[6],c,[1,93]); a=a[7:]
