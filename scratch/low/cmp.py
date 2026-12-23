import cv2,sys,numpy as np
# cmp.py photo x0 y0 x1 y1 s render out : photo | render | blend with render edges in red
ph,x0,y0,x1,y1,s,rn,out=sys.argv[1],*map(float,sys.argv[2:7]),*sys.argv[7:9]; i=cv2.imread(ph)[int(y0):int(y1),int(x0):int(x1)]; r=cv2.imread(rn); i=cv2.resize(i,(r.shape[1],r.shape[0]),interpolation=cv2.INTER_AREA)
e=cv2.Canny(cv2.cvtColor(r,cv2.COLOR_BGR2GRAY),60,150); b=i.copy(); b[e>0]=(40,40,255); cv2.imwrite(out,np.vstack([b,r]) if r.shape[1]>r.shape[0]*1.3 else np.hstack([b,r]))
