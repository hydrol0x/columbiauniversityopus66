# pvc.py OUT SEC...: [frame | preview] over [preview edges on frame]
import cv2,sys,os,numpy as np
os.environ["OPENBLAS_NUM_THREADS"]="1"; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as vm
S='/tmp/claude-0/s/948675706019/scratchpad/hartley2/'; R=[]
for s in sys.argv[2:]:
    r=cv2.imread(S+'pv_/'+s+'.ppm')
    if not s.isdigit(): R.append(r); continue
    u=vm.undistort(cv2.imread(S+'../all/f_%04d.jpg'%(int(s)//2+1)),vm.FOV,vm.K1); e=cv2.Canny(r,40,110); o=u.copy(); o[e>0]=(60,60,255); R.append(np.hstack([o,r]))
w=max(i.shape[1] for i in R); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(i,0,6,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in R]))
