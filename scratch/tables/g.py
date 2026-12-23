# g.py OUT VIEW U V W [step] : lens-removed film cut-out with a pixel grid in 4K coordinates
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, cv2
o,q,U,V,W=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); st=int(sys.argv[6]) if len(sys.argv)>6 else 100
f,s=F.view(q); u=F.film(f,s); H=W*3//4; x0=max(0,min(3840-W,U-W//2)); y0=max(0,min(2160-H,V-H//2)); c=u[y0:y0+H,x0:x0+W]; k=1900/W; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for x in range((x0//st+1)*st,x0+W,st): X=int((x-x0)*k); cv2.line(c,(X,0),(X,c.shape[0]),(0,255,255) if x%(5*st)==0 else (90,160,160),1); cv2.putText(c,str(x),(X+2,14),0,.45,(0,255,255),1)
for y in range((y0//st+1)*st,y0+H,st): Y=int((y-y0)*k); cv2.line(c,(0,Y),(c.shape[1],Y),(0,255,255) if y%(5*st)==0 else (90,160,160),1); cv2.putText(c,str(y),(2,Y-3),0,.45,(0,255,255),1)
cv2.imwrite(o,c,[1,93])
