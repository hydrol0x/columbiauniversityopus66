"""grid.py IN OUT U0 V0 W H K : crop with coordinates along the edges"""
import sys,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); i,o=sys.argv[1:3]; u0,v0,w,h=[int(q) for q in sys.argv[3:7]]; k=float(sys.argv[7])
if ':' in i:
    import film as F; F.size(3840,2160); f,s=F.view(i); im=F.film(f,s)
else: im=cv2.imread(i)
a=cv2.resize(im[v0:v0+h,u0:u0+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); st=50 if k>=1.5 else 100
for x in range((u0//st+1)*st,u0+w,st): cv2.putText(a,str(x),(int((x-u0)*k)+4,14),0,.5,(0,255,255),1); cv2.line(a,(int((x-u0)*k),0),(int((x-u0)*k),12),(0,255,255),2)
for y in range((v0//st+1)*st,v0+h,st): cv2.line(a,(0,int((y-v0)*k)),(12,int((y-v0)*k)),(0,255,255),2); cv2.putText(a,str(y),(14,int((y-v0)*k)+5),0,.5,(0,255,255),1)
cv2.imwrite(o,a)
