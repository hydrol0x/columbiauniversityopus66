# ground from above out of any film view, on a plane: dr.py OUT VIEW x0 y0 x1 y1 pxm z   (film only, solved camera)
import sys,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
out,q=sys.argv[1:3]; x0,y0,x1,y1,k,z=map(float,sys.argv[3:9]); f,s=F.view(q); c=F.cam(f,s); i=F.film(f,s) if len(sys.argv)<10 else cv2.imread(sys.argv[9]); F.size(3840,2160)
W,H=int((x1-x0)*k),int((y1-y0)*k); X,Y=np.meshgrid(x0+(np.arange(W)+.5)/k,y1-(np.arange(H)+.5)/k); P=np.stack([X.ravel(),Y.ravel(),np.full(X.size,z)],1); uv,d=v.project(P,c); uv=np.asarray(uv,np.float32).reshape(H,W,2); o=cv2.remap(i,uv[...,0],uv[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=(60,0,60)); o[np.asarray(d).reshape(H,W)<.3]=(60,0,60)
st=max(1,int(round((x1-x0)/14)))
for a in np.arange(np.ceil(x0),x1,st): u=int((a-x0)*k); cv2.line(o,(u,H-14),(u,H),(0,255,255),1); cv2.putText(o,'%g'%a,(u+2,H-16),0,.45,(0,255,255),1)
for b in np.arange(np.ceil(y0),y1,st): w=int((y1-b)*k); cv2.line(o,(0,w),(14,w),(0,255,255),1); cv2.putText(o,'%g'%b,(16,w+4),0,.45,(0,255,255),1)
cv2.imwrite(out,o,[1,93]); print(o.shape,np.round(c,2).tolist())
