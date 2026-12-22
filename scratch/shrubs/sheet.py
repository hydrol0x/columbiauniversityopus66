import cv2,sys,numpy as np
o,c=sys.argv[1],int(sys.argv[2]); I=[cv2.resize(cv2.imread(f),(1800//c,1800//c*9//16),interpolation=cv2.INTER_AREA) for f in sys.argv[3:]]
for i,f in zip(I,sys.argv[3:]): cv2.putText(i,f.split('/')[-1],(8,20),0,.6,(0,255,255),2)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
