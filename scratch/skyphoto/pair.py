# pair.py DIR OUT.jpg COLS IDS...: photo | ours, local only
import sys,numpy as np,cv2; sys.argv,a=[sys.argv[0],sys.argv[1]],sys.argv; sys.path.insert(0,a[0].rsplit('/',1)[0]); import cm
R=[]
for i in a[4:]:
    z,o,p,m,q,dep=cm.load(i,a[1]); r=np.hstack([p,o]); r=(r[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(r,i,(8,30),0,1,(0,255,255),2); R.append(r)
n=int(a[3]); 
while len(R)%n: R.append(np.zeros_like(R[0]))
s=np.vstack([np.hstack(R[k:k+n]) for k in range(0,len(R),n)]); w=1920; cv2.imwrite(a[2],cv2.resize(s,(w,int(s.shape[0]*w/s.shape[1])),interpolation=cv2.INTER_AREA),[1,90])
