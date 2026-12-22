import cv2,numpy as np,sys
out=sys.argv[1]; R=[]
for n in sys.argv[2].split(','):
    a,b=[cv2.imread(f'{d}/{n}.jpg') for d in ('bef','new')]
    for t,x in (('before',a),('after',b)): cv2.putText(x,t,(12,30),0,.9,(0,255,255),2)
    R.append(np.hstack([a,b]))
cv2.imwrite(out,np.vstack(R),[1,88])
