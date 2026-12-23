import sys,cv2,numpy as np
# DIR OUT H names... : pairs scaled to height H, packed in rows of width 2400
d,o,H=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=[];row=[];w=0
for n in sys.argv[4:]:
    i=cv2.imread(f'{d}/{n}.jpg'); s=H/i.shape[0]; i=cv2.resize(i,(int(i.shape[1]*s),H),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); cv2.putText(i,n,(6,22),0,.7,(0,255,255),2)
    if w+i.shape[1]>2560 and row: R.append(np.hstack(row)); row=[]; w=0
    row.append(i); w+=i.shape[1]+6; row.append(np.zeros((H,6,3),np.uint8))
R.append(np.hstack(row)); W=max(r.shape[1] for r in R); cv2.imwrite(o,np.vstack([np.pad(r,((0,6),(0,W-r.shape[1]),(0,0))) for r in R]),[1,90])
