# flat.py OUT VIEW X0 Y0 X1 Y1 [Z] [PPM]: film ground rectified with the refined camera, east right, north up, ruler each metre
import sys,os,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/sipa4k')
from me import *; import film as F, inspect
o,q=sys.argv[1:3]; x0,y0,x1,y1=map(float,sys.argv[3:7]); z=float(sys.argv[7]) if len(sys.argv)>7 else 48.42; ppm=float(sys.argv[8]) if len(sys.argv)>8 else 300
f,s=q.split(':'); im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/sipa_big/u_%s_%s.png'%(f,s))
if im is None: F.size(3840,2160); im=F.film(f,s)
W,H=int((x1-x0)*ppm),int((y1-y0)*ppm); c=C[q]
P=np.array([[x0,y1,z],[x1,y1,z],[x1,y0,z],[x0,y0,z]]); uv=np.array([proj(c,p) for p in P],np.float32); M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),uv)
g=cv2.warpPerspective(im,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
for k in range(int(np.ceil(x0)),int(x1)+1): X=int((k-x0)*ppm); cv2.line(g,(X,0),(X,12),(0,0,255),2); cv2.putText(g,str(k),(X+3,12),0,.45,(0,255,255),1)
for k in range(int(np.ceil(y0)),int(y1)+1): Y=int((y1-k)*ppm); cv2.line(g,(0,Y),(12,Y),(0,0,255),2); cv2.putText(g,str(k),(14,Y+4),0,.45,(0,255,255),1)
cv2.imwrite(o,g,[1,93]); print(g.shape,uv.astype(int).tolist())
