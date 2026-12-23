# ground seen square from above: rect.py OUT x0 y0 x1 y1 pxPerM z [tag]   photo | ours ; north (y) to the right, west (x smaller) up
import sys; from up import *; import cv2
c=json.load(open('up.json')); out,x0,y0,x1,y1,s,z=sys.argv[1],*map(float,sys.argv[2:8]); tag=sys.argv[8] if len(sys.argv)>8 else 'b'
W=int((y1-y0)*s); H=int((x1-x0)*s); Y,X=np.meshgrid(y0+(np.arange(W)+.5)/s,x0+(np.arange(H)+.5)/s); P=np.stack([X,Y,np.full_like(X,z)],-1).reshape(-1,3); q=pj(c,P).astype(np.float32); mx=q[:,0].reshape(H,W); my=q[:,1].reshape(H,W); R=[]
for f in ('../userphotos/noco_plaza_autumn.jpg',f'u_{tag}.jpg'):
    im=cv2.imread(f); r=cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderValue=(60,0,60))
    st=1 if s<250 else .25
    for g in np.arange(np.ceil(y0/st)*st,y1,st): a=int((g-y0)*s); cv2.line(r,(a,0),(a,8),(0,255,255),1); cv2.putText(r,f'{g:g}',(a+2,18),0,.4,(0,255,255),1)
    for g in np.arange(np.ceil(x0/st)*st,x1,st): b=int((g-x0)*s); cv2.line(r,(0,b),(8,b),(0,255,255),1); cv2.putText(r,f'{g:g}',(10,b+4),0,.4,(0,255,255),1)
    R.append(r); R.append(np.full((6,W,3),255,np.uint8))
cv2.imwrite(out,np.vstack(R[:-1]) if W>H else np.hstack([R[0],np.full((H,6,3),255,np.uint8),R[2]]))
