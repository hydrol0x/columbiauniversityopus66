import cv2,sys,numpy as np
a=cv2.imread(sys.argv[1]); r=[a[i*360:(i+1)*360,:] for i in range(a.shape[0]//360)]
r=[np.hstack([q[:,:640],q[:,1280:]]) for q in r]
if len(r)%2: r.append(np.zeros_like(r[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
