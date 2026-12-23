import sys,cv2,numpy as np
o=sys.argv[1]; r=[]
for f in sys.argv[2:]:
    i=cv2.imread(f); r.append(cv2.resize(i,(1000,int(i.shape[0]*1000/i.shape[1])),interpolation=cv2.INTER_AREA))
h=max(i.shape[0] for i in r); r=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,6,cv2.BORDER_CONSTANT) for i in r]; cv2.imwrite(o,np.hstack(r),[1,88])
