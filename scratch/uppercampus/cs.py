import cv2,sys,numpy as np
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); S=[int(s) for s in sys.argv[4:]]
h=w*9//16; T=[]
for s in S:
    im=cv2.resize(cv2.imread(f'all/f_{s//2+1:04d}.jpg'),(w,h),interpolation=cv2.INTER_AREA if w<640 else cv2.INTER_CUBIC); cv2.putText(im,str(s),(5,20),0,.6,(0,255,255),2); T.append(im)
while len(T)%cols: T.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]))
