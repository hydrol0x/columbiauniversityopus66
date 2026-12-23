import sys; from heroes import *
a=sys.argv; Tr=skel(*[float(q) for q in a[4:8]],feat=B+'/features_t.json'); k=int(a[2])
cv2.imwrite(a[1],np.vstack([np.hstack([draw(float(s),Tr,cv2.resize(frame(int(float(s))),None,fx=k,fy=k),None,k,int(a[3])) for s in r.split(',')]) for r in a[8:]]),[1,90])
