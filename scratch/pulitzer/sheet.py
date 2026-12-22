import cv2,sys,numpy as np
# sheet.py OUT cols w files...
out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for f in sys.argv[4:]:
    im=cv2.imread(f)
    if im is None: print('missing',f); continue
    h=int(im.shape[0]*w/im.shape[1]); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(im,f.split('/')[-1][:-4],(4,16),0,.5,(0,255,255),1); T.append(im)
rows=[]
for k in range(0,len(T),c):
    r=T[k:k+c]; H=max(a.shape[0] for a in r); r=[cv2.copyMakeBorder(a,0,H-a.shape[0],0,2,cv2.BORDER_CONSTANT) for a in r]
    while len(r)<c: r.append(np.zeros((H,w+2,3),np.uint8))
    rows.append(np.hstack(r))
cv2.imwrite(out,np.vstack(rows),[1,90])
