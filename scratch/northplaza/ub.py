# the owner's photograph above ours: ub.py OUT TAG x0 y0 x1 y1 scale step
import cv2,numpy as np,sys
out,tag=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7]); st=int(sys.argv[8]); R=[]
for f in ('../userphotos/noco_plaza_autumn.jpg',f'u_{tag}.jpg'):
    c=cv2.resize(cv2.imread(f)[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
    for x in range((x0+st-1)//st*st,x1,st): X=int((x-x0)*s); cv2.line(c,(X,0),(X,12),(0,255,255),2); cv2.putText(c,str(x),(X+2,12),0,.45,(0,0,255),1)
    for y in range((y0+st-1)//st*st,y1,st): Y=int((y-y0)*s); cv2.line(c,(0,Y),(12,Y),(0,255,255),2); cv2.putText(c,str(y),(2,Y+12),0,.45,(0,0,255),1)
    R.append(c)
cv2.imwrite(out,np.vstack(R))
