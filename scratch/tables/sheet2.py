# sheet2.py OUT W files... : two columns
import cv2,sys,numpy as np
o,W=sys.argv[1],int(sys.argv[2]); R=[]
for f in sys.argv[3:]:
    i=cv2.imread(f)
    if i is None: print('no',f); continue
    if i.shape[0]>i.shape[1]*1.2: h=i.shape[0]//2; i=np.hstack([i[:h],i[h:2*h]])
    i=cv2.resize(i,(W,int(W*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,f.split('/')[-1][:-4],(6,24),0,.8,(0,255,255),2); R.append(i)
n=max(1,1900//W); rows=[]
for k in range(0,len(R),n):
    r=R[k:k+n]; h=max(i.shape[0] for i in r); rows.append(np.hstack([np.pad(i,((0,h-i.shape[0]),(0,0),(0,0))) for i in r]+[np.zeros((h,W,3),np.uint8)]*(n-len(r))))
cv2.imwrite(o,np.vstack(rows),[1,91])
