"""fl.py OUT W film:sec:x0:y0:x1:y1 (shares of the frame) ... stacked film crops at width W"""
import sys,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; R=[]; W=int(sys.argv[2])
for a in sys.argv[3:]:
    n,k,*b=a.split(':'); im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); h,w=im.shape[:2]; b=[float(x) for x in b]; c=im[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)]; c=cv2.resize(c,(W,int(c.shape[0]*W/c.shape[1])),interpolation=cv2.INTER_AREA if c.shape[1]>W else cv2.INTER_CUBIC); cv2.putText(c,'%s %s %dx%d'%(n,k,w,h),(6,20),0,.6,(0,0,255),2); R.append(c)
cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
