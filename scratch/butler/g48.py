import sys; sys.path.insert(0,'.')
from und import *
import cv2,numpy as np
S=5
for sec in (1744,1748):
    im=cv2.resize(vm.undistort(pic(sec),vm.FOV,vm.K1),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    g=cv2.GaussianBlur(im,(0,0),4); im=cv2.addWeighted(im,1.7,g,-.7,0)
    for x in range(0,640,20): cv2.line(im,(x*S,0),(x*S,1800),(0,255,255) if x%100==0 else (0,160,160),1); cv2.putText(im,str(x),(x*S+2,12+900*0),0,.45,(0,255,0),1); cv2.putText(im,str(x),(x*S+2,912),0,.45,(0,255,0),1)
    for y in range(0,360,20): cv2.line(im,(0,y*S),(3200,y*S),(0,160,160),1); cv2.putText(im,str(y),(2,y*S-2),0,.45,(0,255,0),1); cv2.putText(im,str(y),(1602,y*S-2),0,.45,(0,255,0),1)
    cv2.imwrite(f'g_{sec}_a.jpg',im[900:1800,0:1600]); cv2.imwrite(f'g_{sec}_b.jpg',im[900:1800,1600:3200]); cv2.imwrite(f'g_{sec}_c.jpg',im[0:900,600:2200])
