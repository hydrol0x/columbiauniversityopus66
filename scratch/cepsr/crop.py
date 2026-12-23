import cv2,sys,numpy as np
o=sys.argv[1]; P=[]
for a in sys.argv[2:]:
    f,x,y,w,h=a.split(','); i=cv2.imread(f); P.append(cv2.resize(i[int(y):int(y)+int(h),int(x):int(x)+int(w)],(int(int(w)*900/int(h)),900),interpolation=cv2.INTER_CUBIC))
g=np.hstack(P); s=min(1,1900/g.shape[1]); cv2.imwrite(o,cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,90])
