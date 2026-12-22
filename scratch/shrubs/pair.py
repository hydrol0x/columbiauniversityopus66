import sys,cv2,numpy as np
d,o,n=sys.argv[1],sys.argv[2],sys.argv[3:]; r=[]
for k in n: i=cv2.imread(f'{d}/{k}.jpg'); cv2.putText(i,k,(8,34),0,1.2,(0,255,255),3); r.append(cv2.resize(i,(1700,638),interpolation=cv2.INTER_AREA))
cv2.imwrite(o,np.vstack(r))
