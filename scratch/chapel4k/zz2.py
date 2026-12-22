import cv2,numpy as np
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def c(f,n,x,y,w,h,s=1.): i=cv2.imread(f'{R}{f}/f_{n:04d}.jpg')[y:y+h,x:x+w]; return cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
import sys
a=sys.argv[1:]; o=a[0]; T=[]
for q in a[1:]:
    f,n,x,y,w,h,s=q.split(','); T.append(c(f,int(n),int(x),int(y),int(w),int(h),float(s)))
H=max(t.shape[0] for t in T); T=[cv2.copyMakeBorder(t,0,H-t.shape[0],0,6,cv2.BORDER_CONSTANT) for t in T]; cv2.imwrite(o,np.hstack(T))
