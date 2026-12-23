# fc.py OUT FILMVIEW x0 y0 W H scale : undistorted film crop with pixel rulers
import sys,cv2
o,q=sys.argv[1:3]; x0,y0,W,H=map(int,sys.argv[3:7]); t=float(sys.argv[7]); 
import os
p='/tmp/claude-0/s/948675706019/scratchpad/plaza/film/'+q.replace(':','_')+'.jpg'
if not os.path.exists(p):
    sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; f,s=F.view(q); cv2.imwrite(p,F.film(f,s),[1,95])
d=len(sys.argv)>8; 
if d: p=p.replace('/film/','/'+sys.argv[8]+'/')
i=cv2.imread(p)[y0:y0+H,x0:x0+W]; i=cv2.resize(i,None,fx=t,fy=t,interpolation=cv2.INTER_CUBIC if t>1 else cv2.INTER_AREA)
st=50 if t>=1.5 else 100
for x in range((x0//st+1)*st,x0+W,st): u=int((x-x0)*t); cv2.line(i,(u,0),(u,10),(0,255,255),1); cv2.putText(i,str(x),(u-14,24),0,.42,(0,255,255),1)
for y in range((y0//st+1)*st,y0+H,st): u=int((y-y0)*t); cv2.line(i,(0,u),(10,u),(0,255,255),1); cv2.putText(i,str(y),(12,u+4),0,.42,(0,255,255),1)
cv2.imwrite(o,i,[1,94])
