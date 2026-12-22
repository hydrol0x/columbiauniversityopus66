# big.py OUT SEC x0 y0 x1 y1 scale : frame crop beside preview crop (preview must be rendered at 1920x1080 -> pv_/SEC_b.ppm if present)
import cv2,sys,os,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as vm
S='/tmp/claude-0/s/948675706019/scratchpad/hartley/'; o,s=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); k=float(sys.argv[7])
u=vm.undistort(cv2.imread(S+'../all/f_%04d.jpg'%(int(s)//2+1)),vm.FOV,vm.K1); r=cv2.imread(S+'pv_/'+s+'.ppm'); q=r.shape[1]//u.shape[1]
a=cv2.resize(u[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); b=cv2.resize(r[y0*q:y1*q,x0*q:x1*q],(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA if q>k else cv2.INTER_CUBIC)
cv2.imwrite(o,np.hstack([a,np.zeros((a.shape[0],8,3),np.uint8),b]) if a.shape[1]<1000 else np.vstack([a,np.zeros((8,a.shape[1],3),np.uint8),b]))
