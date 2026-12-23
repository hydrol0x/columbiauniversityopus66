import cv2,numpy as np,sys
# ov.py IN OUT scale [x0 y0 x1 y1]: film | ours side by side (4K crop)
i=cv2.imread(sys.argv[1]); a=i[0:2160]; b=i[2160:]; k=float(sys.argv[3])
if len(sys.argv)>4: x0,y0,x1,y1=map(int,sys.argv[4:8]); a=a[y0:y1,x0:x1]; b=b[y0:y1,x0:x1]
f=np.hstack if a.shape[1]<=a.shape[0]*1.3 or len(sys.argv)>8 else np.vstack
cv2.imwrite(sys.argv[2],cv2.resize(f([a,b]),None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
