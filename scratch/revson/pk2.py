import cv2,numpy as np,sys
# pk2.py R.jpg : splits a comparison sheet into p1..pN with 2 rows (video|render) each at 1.5x
a=cv2.imread(sys.argv[1]); n=a.shape[0]//360; pre=sys.argv[2]
for g in range(0,n,2):
    out=[]
    for r in range(g,min(n,g+2)): x=a[r*360:(r+1)*360]; out.append(np.hstack([x[:,:640],x[:,1280:1920]]))
    cv2.imwrite('%s%d.jpg'%(pre,g//2+1),cv2.resize(np.vstack(out),None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),[1,90])
