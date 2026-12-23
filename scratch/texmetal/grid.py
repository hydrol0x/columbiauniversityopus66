import sys,cv2,numpy as np
o,c=sys.argv[1],int(sys.argv[2]); I=[]
for a in sys.argv[3:]:
    p=a.split('@'); im=cv2.imread(p[0]); 
    if len(p)>1: x0,y0,x1,y1=[float(v) for v in p[1].split(',')]; h,w=im.shape[:2]; im=im[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    I.append((p[0].split('/')[-1][:-4],im))
W=1920//c; R=[]
for n,im in I: im=cv2.resize(im,(W,int(im.shape[0]*W/im.shape[1])),interpolation=cv2.INTER_AREA if im.shape[1]>W else cv2.INTER_CUBIC); cv2.putText(im,n,(6,18),0,.55,(0,255,255),1,cv2.LINE_AA); R.append(im)
rows=[]
for i in range(0,len(R),c):
    r=R[i:i+c]; h=max(x.shape[0] for x in r); r=[np.pad(x,((0,h-x.shape[0]),(0,0),(0,0))) for x in r]
    while len(r)<c: r.append(np.zeros((h,W,3),np.uint8))
    rows.append(np.hstack(r))
cv2.imwrite(o,np.vstack(rows),[1,92])
