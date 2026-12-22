# sh2.py DIR OUT names...: two pairs a row at half size
import cv2,sys,numpy as np
d,o,n=sys.argv[1],sys.argv[2],sys.argv[3:]; r=[cv2.resize(cv2.imread(f'{d}/{k}.jpg'),(1280,480),interpolation=cv2.INTER_AREA) for k in n]
for i,k in zip(r,n): cv2.putText(i,k,(8,22),0,.7,(0,255,255),2)
if len(r)%2: r.append(r[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
