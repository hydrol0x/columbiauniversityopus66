import cv2,sys,numpy as np
out,cols=sys.argv[1],int(sys.argv[2]); r=[]
for s in sys.argv[3:]:
    s=int(s); i=cv2.imread(f'../all/f_{s//2+1:04d}.jpg'); cv2.putText(i,f'{s}s',(4,16),0,.5,(0,255,255),1); r.append(i)
while len(r)%cols: r.append(np.zeros_like(r[0]))
cv2.imwrite(out,np.vstack([np.hstack(r[k:k+cols]) for k in range(0,len(r),cols)]))
