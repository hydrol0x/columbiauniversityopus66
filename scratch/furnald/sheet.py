import cv2,glob,sys,numpy as np
fs=[f for d in sys.argv[2:] for f in sorted(glob.glob(d+'/*')) if f.lower().endswith(('jpg','jpeg','png'))][:40]
t=[]
for f in fs:
    i=cv2.imread(f)
    if i is None: continue
    k=min(320/i.shape[1],240/i.shape[0]); j=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); c=np.zeros((240,320,3),np.uint8); c[:j.shape[0],:j.shape[1]]=j; cv2.putText(c,f.split('/')[-1][:30],(3,232),0,.45,(0,255,255),1); t.append(c)
while len(t)%6: t.append(np.zeros((240,320,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(t[k:k+6]) for k in range(0,len(t),6)]))
