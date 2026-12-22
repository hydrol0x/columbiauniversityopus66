# g4.py OUT SECS... : undistorted frames with pixel ruler, 1.5x, two per row
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees'); from tk import *
o=[]
for s in sys.argv[2:]:
    u=v.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)),v.FOV,v.K1); k=1.5; u=cv2.resize(u,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for x in range(0,641,20): cv2.line(u,(int(x*k),0),(int(x*k),5 if x%100 else 540),(0,255,255) if x%100==0 else (0,200,0),1); 
    for x in range(0,641,20):
        if x%40==0: cv2.putText(u,str(x),(int(x*k)+1,16),0,.36,(0,0,255),1)
    for y in range(0,361,20): cv2.line(u,(0,int(y*k)),(5 if y%100 else 960,int(y*k)),(0,255,255) if y%100==0 else (0,200,0),1); cv2.putText(u,str(y),(8,int(y*k)+4),0,.34,(0,0,255),1)
    cv2.putText(u,s,(880,30),0,.9,(0,0,255),2); o.append(u)
if len(o)%2: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,88])
