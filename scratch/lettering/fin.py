# fin.py OUT W name:sec:filmbox:ourbox ... : film | before | after, 4K
import sys,io,contextlib; O='/tmp/claude-0/s/948675706019/scratchpad/lettering/'; sys.path.insert(0,O); A=sys.argv[1:]; sys.argv=['x','list']
with contextlib.redirect_stdout(io.StringIO()): import let
import cv2,numpy as np
W=int(A[1]); R=[]
for q in A[2:]:
    n,s,b=q.split(':')[:3]; s=int(s); x0,y0,x1,y1=map(int,b.split(',')); h=int(W*(y1-y0)/(x1-x0)); T=[]
    for i,(im,l) in enumerate(((let.film(s),f'film {s} s'),(cv2.imread(O+f'b7/t{s:04d}.jpg'),'before'),(cv2.imread(O+f'k5/t{s:04d}.jpg'),'after'))):
        c=np.zeros((h,W,3),np.uint8) if im is None else cv2.resize(im[y0:y1,x0:x1],(W,h),interpolation=cv2.INTER_CUBIC if W>x1-x0 else cv2.INTER_AREA); l=l if i else l+' '+n; cv2.putText(c,l,(8,22),0,.65,(0,0,0),4); cv2.putText(c,l,(8,22),0,.65,(0,255,255),1); T.append(c); T.append(np.zeros((h,6,3),np.uint8))
    R.append(np.hstack(T)); R.append(np.zeros((6,R[-1].shape[1],3),np.uint8))
cv2.imwrite(A[0],np.vstack(R),[1,90])
