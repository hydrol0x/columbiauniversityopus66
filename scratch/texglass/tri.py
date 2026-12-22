# tri.py OUT NAME WIDTH names... : film | main | mine, rows
import cv2,numpy as np,sys
o,n,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=[]
for k in sys.argv[4:]:
    a=cv2.imread(f'{n}_b/{k}.jpg'); b=cv2.imread(f'{n}_a/{k}.jpg'); w=a.shape[1]//2; h=int(W*a.shape[0]/w); q=[cv2.resize(x,(W,h),interpolation=cv2.INTER_AREA) for x in (a[:,:w],a[:,w:2*w],b[:,w:2*w])]
    for x,t in zip(q,(k+' film','main','mine')): cv2.putText(x,t,(6,20),0,.6,(0,0,0),4); cv2.putText(x,t,(6,20),0,.6,(0,255,255),2)
    R.append(np.hstack(q))
cv2.imwrite(o,np.vstack(R),[1,90])
