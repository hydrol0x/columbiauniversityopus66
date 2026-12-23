# pc.py OUT SEC scale x0 y0 x1 y1 : undistorted frame crop | preview crop, edges option
import cv2,sys,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as vm
S='/tmp/claude-0/s/948675706019/scratchpad/hartley2/'; o,s,k=sys.argv[1],sys.argv[2],float(sys.argv[3]); x0,y0,x1,y1=map(int,sys.argv[4:8]) if len(sys.argv)>7 else (0,0,640,360)
import os
f=S+f'sr/{s}.png'; u=cv2.imread(f) if os.path.exists(f) else vm.undistort(cv2.imread(S+'../all/f_%04d.jpg'%(int(s)//2+1)),vm.FOV,vm.K1); r=cv2.imread(S+'pv_/'+s+'.ppm')
def crop(i): q=i.shape[1]/640; c=i[int(y0*q):int(y1*q),int(x0*q):int(x1*q)]; return cv2.resize(c,(int((x1-x0)*k),int((y1-y0)*k)),interpolation=cv2.INTER_CUBIC if q<k else cv2.INTER_AREA)
a,b=crop(u),crop(r)
if 'e' in sys.argv: e=cv2.Canny(b,40,110); a=a.copy(); a[e>0]=(60,60,255)
cv2.imwrite(o,np.vstack([a,b]) if (x1-x0)*k>1000 else np.hstack([a,b]))
