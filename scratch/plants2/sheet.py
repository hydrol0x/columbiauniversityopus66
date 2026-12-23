# sheet.py OUT WIDTH COLS file... : pictures side by side
import sys,cv2,numpy as np
o,W,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[cv2.imread(p) for p in sys.argv[4:]]; w=W//c; R=[]
for i in range(0,len(L),c):
    r=[]
    for j,p in enumerate(L[i:i+c]):
        q=cv2.resize(p,(w,p.shape[0]*w//p.shape[1]),interpolation=cv2.INTER_AREA); t=sys.argv[4+i+j].split('/')[-1][:-4]; cv2.putText(q,t,(5,16),0,.5,(0,0,0),4); cv2.putText(q,t,(5,16),0,.5,(0,255,255),1); r.append(q)
    h=max(q.shape[0] for q in r); r=[cv2.copyMakeBorder(q,0,h-q.shape[0],0,0,0) for q in r]
    while len(r)<c: r.append(np.zeros_like(r[0]))
    R.append(np.hstack(r))
cv2.imwrite(o,np.vstack(R),[1,88])
