import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2
# und.py VIEW U0 V0 U1 V1 scale out  : undistorted crop with a coordinate grid
a=sys.argv[1:]
while a:
    f,s=F.view(a[0]); i=F.film(f,s); x0,y0,x1,y1=map(int,a[1:5]); k=float(a[5]); c=cv2.resize(i[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    st=100 if k<3 else 50
    for g in range((x0//st+1)*st,x1,st): x=int((g-x0)*k); cv2.line(c,(x,0),(x,c.shape[0]),(0,255,255),1) if len(a)>7 and a[7]=='g' else cv2.line(c,(x,0),(x,12),(0,255,255),2); cv2.putText(c,str(g),(x+2,12),0,.4,(0,255,0),1)
    for g in range((y0//st+1)*st,y1,st): y=int((g-y0)*k); cv2.line(c,(0,y),(c.shape[1],y),(0,255,255),1) if len(a)>7 and a[7]=='g' else cv2.line(c,(0,y),(12,y),(0,255,255),2); cv2.putText(c,str(g),(2,y-2),0,.4,(0,255,0),1)
    cv2.imwrite(a[6],c,[1,93]); a=a[8:] if len(a)>7 else []
