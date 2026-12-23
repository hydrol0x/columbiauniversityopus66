import sys,cv2,numpy as np
# pairs.py OUT TAG W SEC...
W=int(sys.argv[3]); r=[]
for s in sys.argv[4:]:
    r.append(np.hstack([cv2.putText(cv2.resize(cv2.imread(f'k4/tour_{s}_{t}.jpg'),(W,W*9//16),interpolation=cv2.INTER_AREA),f'{s} {t}',(10,24),0,.8,(0,255,255),2) for t in ('film',sys.argv[2])]))
cv2.imwrite(sys.argv[1],np.vstack(r),[1,90])
