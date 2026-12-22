import sys,cv2,glob,numpy as np
o,W,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for f in sys.argv[4:]:
    i=cv2.imread(f); h=int(i.shape[0]*W/i.shape[1]); T.append(cv2.resize(i,(W,h),interpolation=cv2.INTER_AREA))
H=max(t.shape[0] for t in T); T=[np.vstack([t,np.zeros((H-t.shape[0],W,3),np.uint8)]) for t in T]
while len(T)%n: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[a:a+n]) for a in range(0,len(T),n)]),[1,90])
