import sys,cv2,numpy as np
o=sys.argv[1]; r=[]
for f in sys.argv[2:]:
    i=cv2.imread(f); r.append(cv2.resize(i,(1900,int(i.shape[0]*1900/i.shape[1])),interpolation=cv2.INTER_AREA))
cv2.imwrite(o,np.vstack(r),[1,88])
