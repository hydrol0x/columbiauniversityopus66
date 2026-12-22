import cv2,numpy as np,sys
# ba.py OUT DIR views...: before | after
r=[]
for v in sys.argv[3:]:
    a=cv2.imread(f'before/{v}.jpg');b=cv2.imread(f'{sys.argv[2]}/{v}.jpg');cv2.putText(b,v,(10,30),0,.9,(0,255,255),2);r.append(np.hstack([a,b]))
cv2.imwrite(sys.argv[1],np.vstack(r))
