# ph.py OUT x0 y0 x1 y1 scale : crop of the 2026 street photograph with a pixel ruler
import cv2,sys,numpy as np,glob
x0,y0,x1,y1,sc=[int(float(v)) for v in sys.argv[2:7]]; i=cv2.imread(glob.glob('/tmp/claude-0/s/948675706019/scratchpad/loc/img/nurses*23616r.jpg')[0])[y0:y1,x0:x1]; i=cv2.resize(i,None,fx=sc,fy=sc,interpolation=cv2.INTER_LANCZOS4)
if len(sys.argv)<=7:
    for u in range((x0+9)//10*10,x1,10): cv2.line(i,((u-x0)*sc,0),((u-x0)*sc,8 if u%50 else 9999),(0,255,255),1); cv2.putText(i,str(u),((u-x0)*sc+1,18),0,.36,(0,255,0),1)
    for v in range((y0+9)//10*10,y1,10): cv2.line(i,(0,(v-y0)*sc),(8 if v%50 else 9999,(v-y0)*sc),(0,255,255),1); cv2.putText(i,str(v),(10,(v-y0)*sc+4),0,.36,(0,255,0),1)
cv2.imwrite(sys.argv[1],i)
