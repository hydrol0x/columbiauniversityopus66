import cv2,sys,numpy as np
o=sys.argv[1]; d=sys.argv[2]; n=sys.argv[3:]; R=[]; W=1900
for i in range(0,len(n),2):
    r=[]
    for x in n[i:i+2]:
        a=cv2.imread(f'{d}/{x}.jpg'); a=cv2.resize(a,(W//2,int(a.shape[0]*W/2/a.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(a,x,(8,24),0,.8,(0,0,0),4); cv2.putText(a,x,(8,24),0,.8,(0,255,255),2); r.append(a)
    h=max(a.shape[0] for a in r); r=[np.vstack([a,np.zeros((h-a.shape[0],a.shape[1],3),np.uint8)]) for a in r]; R.append(np.hstack(r) if len(r)>1 else np.hstack([r[0],r[0]*0]))
cv2.imwrite(o,np.vstack(R),[1,92])
