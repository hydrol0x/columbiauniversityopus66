# plan.py OUT x0 y0 x1 y1 z mm view[=cams key] ... : frames laid on a level plane, uptown up
import sys,json,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.argv,A=[sys.argv[0]],sys.argv
import film as F; v=F.v
C=json.load(open(S+'fairchild/cams.json')); out=A[1]; x0,y0,x1,y1,z,mm=map(float,A[2:8]); W=int((x1-x0)*1000/mm); H=int((y1-y0)*1000/mm); rows=[]
gx,gy=np.meshgrid(x0+(np.arange(W)+.5)*mm/1000,y1-(np.arange(H)+.5)*mm/1000); P=np.stack([gx,gy,np.full_like(gx,z)],-1).reshape(-1,3)
for q in A[8:]:
    k=q.replace('tour:','t').replace('kid:','kid').replace('feb21:','feb'); f,s=F.view(q); c=C.get(k) or F.cam(f,s); im=F.film(f,s); uv,d=v.project(P,c); uv=np.array(uv,np.float32).reshape(H,W,2); d=np.array(d).reshape(H,W); o=cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR); o[d<.3]=0
    cv2.putText(o,q,(6,16),0,.5,(0,255,255),1); rows.append(o); rows.append(np.full((H,4,3),(255,0,255),np.uint8))
cv2.imwrite(out,np.concatenate(rows,1)); print(W,H)
