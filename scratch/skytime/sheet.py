# sheet.py OUT.jpg cols width img...: contact sheet with names
import sys,cv2,numpy as np,os
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for p in sys.argv[4:]:
    i=cv2.imread(p); h=int(i.shape[0]*w/i.shape[1]); i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,os.path.basename(p)[:-4],(6,18),0,.55,(0,0,0),4); cv2.putText(i,os.path.basename(p)[:-4],(6,18),0,.55,(0,255,255),1); T.append(i)
h=max(t.shape[0] for t in T); T=[np.vstack([t,np.zeros((h-t.shape[0],w,3),np.uint8)]) for t in T]
while len(T)%c: T.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[1,88])
