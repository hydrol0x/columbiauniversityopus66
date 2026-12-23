import cv2,sys,numpy as np
out,cols,sz=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=[]
for f in sys.argv[4:]:
    a=cv2.imread(f); 
    if a is None: continue
    s=min(a.shape[:2]);a=cv2.resize(a[:s,:s],(sz,sz),interpolation=cv2.INTER_AREA);n=f.split('/')[-1].rsplit('.',1)[0]
    cv2.putText(a,n,(3,14),0,.42,(0,0,0),3);cv2.putText(a,n,(3,14),0,.42,(0,255,255),1);T.append(a)
while len(T)%cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.concatenate([np.concatenate(T[i:i+cols],1) for i in range(0,len(T),cols)]),[1,88])
