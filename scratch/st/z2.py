import cv2,numpy as np,sys
# z2.py OUT H file:x0,y0,x1,y1[:gamma] ...  pairs film|ours from 5120 wide pictures
out=sys.argv[1]; H=int(sys.argv[2]); R=[]
for a in sys.argv[3:]:
    f,b=a.split(':')[:2]; g=float(a.split(':')[2]) if a.count(':')>1 else .7; x0,y0,x1,y1=map(int,b.split(',')); im=cv2.imread(f); w=im.shape[1]//2
    t=[cv2.resize((np.clip((q[y0:y1,x0:x1]/255.)**g,0,1)*255).astype(np.uint8),(int(H*(x1-x0)/(y1-y0)),H),interpolation=cv2.INTER_CUBIC) for q in (im[:,:w],im[:,w:])]; R.append(np.hstack(t))
W=max(r.shape[1] for r in R); cv2.imwrite(out,np.vstack([np.pad(r,((0,4),(0,W-r.shape[1]),(0,0))) for r in R]),[1,90])
