import sys,cv2,numpy as np
o,d,ns,w,c=sys.argv[1],sys.argv[2],sys.argv[3].split(','),int(sys.argv[4]),int(sys.argv[5]); h=w*9//16
I=[cv2.putText(cv2.resize(cv2.imread(f'{d}/{x}.jpg'),(w,h),interpolation=cv2.INTER_AREA),x,(8,h-10),0,.6,(0,255,255),1) for x in ns]
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,90])
