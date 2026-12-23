# square-on picture of a wall plane from a film view: rect.py OUT VIEW axis val u0 u1 z0 z1 pxm ; axis x: wall x=val, u=y; axis y: wall y=val, u=x
import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.argv,a=[sys.argv[0]],sys.argv[1:]
import film as F
o,q,ax=a[:3]; val,u0,u1,z0,z1,pm=map(float,a[3:9]); f,s=F.view(q); c=F.cam(f,s); im=F.film(f,s); w,h=int((u1-u0)*pm),int((z1-z0)*pm)
uu,zz=np.meshgrid(u0+(np.arange(w)+.5)/pm,z1-(np.arange(h)+.5)/pm); X=np.stack([np.full_like(uu,val),uu,zz],-1) if ax=='x' else np.stack([uu,np.full_like(uu,val),zz],-1)
uv,_=F.v.project(X.reshape(-1,3),c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); r=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=(255,0,255)); cv2.imwrite(o,r,[1,95]); V=np.array(c[:3])-X.reshape(-1,3); V/=np.linalg.norm(V,axis=1)[:,None]; n=0 if ax=='x' else 1; ang=np.degrees(np.arccos(np.abs(V[:,n]))).reshape(h,w); R=-V.copy(); R[:,n]*=-1; el=np.degrees(np.arcsin(R[:,2])).reshape(h,w); print(o,'cam',np.round(c[:3],1),'incidence corners',ang[0,0].round(),ang[0,-1].round(),ang[-1,0].round(),ang[-1,-1].round(),'reflected elevation',el[0,0].round(),el[0,-1].round(),el[-1,0].round(),el[-1,-1].round())
np.save(o+'.npy',np.stack([ang,el],-1).astype(np.float32))
