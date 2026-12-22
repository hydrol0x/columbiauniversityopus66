# top.py OUT VIEW z half ppm : film laid flat on the plane z above the fountain's foot, north up, circles every 0.5 m
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/fountain'); from joint import *; import cv2
o,k,z,h,ppm=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); n=int(2*h*ppm); cc=t.C[t.V[k][0]]; x=(np.arange(n)-n/2)/ppm; X,Y=np.meshgrid(x,-x); P=np.stack([cc[0]+X,cc[1]+Y,np.full(X.shape,t.Z0+z)],-1).reshape(-1,3)
q=(P-np.array(cam[k][:3]))@t.v.basis(*[cam[k][i] for i in (3,4,6)]).T; uv=q[:,:2]/np.maximum(q[:,2:],.05)*t.v.focal(cam[k][5])+[1920,1080]; uv[q[:,2]<.3]=-1; m=(uv.reshape(n,n,2)).astype(np.float32); im=cv2.remap(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/fountain/u_'+k.replace(':','_')+'.jpg'),m[...,0],m[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
for r in np.arange(.5,h,.5): cv2.circle(im,(n//2,n//2),int(r*ppm),(0,255,255) if abs(r%1)<.01 else (0,140,140),1); cv2.putText(im,'%.1f'%r,(n//2+int(r*ppm)*7//10,n//2+int(r*ppm)*7//10),0,.4,(0,255,0),1)
cv2.imwrite(o,im,[1,92])
