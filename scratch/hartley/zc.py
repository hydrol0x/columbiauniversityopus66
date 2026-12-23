import cv2,sys,numpy as np
# zc.py OUT scale SEC x0 y0 x1 y1 [SEC ...] contrast-stretched crops stacked
o,k=sys.argv[1],float(sys.argv[2]);a=sys.argv[3:];R=[]
V=None
for i in range(0,len(a),5):
    s=float(a[i]);x0,y0,x1,y1=map(int,a[i+1:i+5])
    if s==int(s) and int(s)%2==0: im=cv2.imread(f'../all/f_{int(s)//2+1:04d}.jpg')
    else:
        V=V or cv2.VideoCapture('/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4');V.set(cv2.CAP_PROP_POS_MSEC,s*1000);im=V.read()[1]
    c=im[y0:y1,x0:x1].astype(np.float32);lo,hi=np.percentile(c,2),np.percentile(c,97);c=np.clip((c-lo)/(hi-lo),0,1)*255;c=cv2.resize(c.astype(np.uint8),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);cv2.putText(c,a[i],(4,14),0,.5,(0,255,255),1);R.append(c)
w=max(c.shape[1] for c in R);R=[cv2.copyMakeBorder(c,0,4,0,w-c.shape[1],cv2.BORDER_CONSTANT) for c in R];cv2.imwrite(o,np.vstack(R))
