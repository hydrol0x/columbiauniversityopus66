import sys,cv2,numpy as np,json
# sheet.py out cols w files...
out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);T=[]
for f in sys.argv[4:]:
    i=cv2.imread(f)
    if i is None: continue
    h=int(w*.75);s=min(w/i.shape[1],h/i.shape[0]);i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);p=np.zeros((h,w,3),np.uint8);p[:i.shape[0],:i.shape[1]]=i
    cv2.putText(p,f.split('/')[-1][:-4],(4,h-6),0,.45,(0,0,0),3);cv2.putText(p,f.split('/')[-1][:-4],(4,h-6),0,.45,(0,255,255),1);T.append(p)
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,85])
