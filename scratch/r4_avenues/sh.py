import sys,cv2,numpy as np
out,W,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for f in sys.argv[4:]:
    i=cv2.imread(f); i=cv2.resize(i,(W,W*i.shape[0]//i.shape[1]),interpolation=cv2.INTER_AREA); cv2.putText(i,f.split('/')[-1][:-4],(6,20),0,.6,(0,0,0),3); cv2.putText(i,f.split('/')[-1][:-4],(6,20),0,.6,(0,255,255),1); T.append(i)
while len(T)%C: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+C]) for k in range(0,len(T),C)]),[1,86])
