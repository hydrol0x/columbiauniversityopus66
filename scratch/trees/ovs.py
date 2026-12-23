"""ovs.py OUT k x0 y0 x1 y1 lev X0 Y0 X1 Y1 SEC...  skeletons over the film"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
from geo import *
a=sys.argv; box=tuple(int(q) for q in a[3:7]); k=int(a[2]); Tr=skel(*[float(q) for q in a[8:12]],feat=B+'/features_t.json'); 
cv2.imwrite(a[1],np.vstack([np.hstack([draw(float(s),Tr,grid(float(s),box,k,40),box,k,int(a[7])) for s in r.split(',')]) for r in a[12:]]),[1,90])
