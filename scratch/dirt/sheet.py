import cv2,numpy as np,sys
o=sys.argv[1]; R=[]
for q in sys.argv[2:]:
    i=cv2.resize(cv2.imread(q+'.jpg'),(960,540),interpolation=cv2.INTER_AREA); cv2.putText(i,q,(8,26),0,.8,(0,255,255),2); R.append(i)
while len(R)%2: R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]),[1,90])
