# rect.py OUT PJ SEC plane=val a0 a1 z0 z1 pxm [IMG]: film (or IMG, a lens-free render "u:path") resampled onto a wall plane; a runs left to right in the picture
import os,sys,math; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ['PJ']=sys.argv[2]
import numpy as np, cv2, ray as R
out,_,sec,pl=sys.argv[1:5]; a0,a1,z0,z1,k=map(float,sys.argv[5:10]); ax,v=pl.split('='); v=float(v)
im=cv2.imread(sys.argv[10][2:] if len(sys.argv)>10 else (f'sr/{sec}.png' if os.path.exists(f'sr/{sec}.png') else '../all/f_%04d.jpg'%(int(sec)//2+1)) ); und=len(sys.argv)>10
nw,nh=int(abs(a1-a0)*k),int((z1-z0)*k); u,w=np.meshgrid(np.arange(nw)+.5,np.arange(nh)+.5); a=a0+(a1-a0)*u/nw; z=z1-(z1-z0)*w/nh
P=np.stack([np.full_like(a,v),a,z] if ax=='x' else [a,np.full_like(a,v),z],-1); c=R.P[sec]; q=(P-np.array(c[:3]))@R.basis(c[3],c[4],c[6]).T; X=q[...,:2]/np.maximum(q[...,2:],.05); r2=(X**2).sum(-1,keepdims=True)
if not und: X=X*(1+R.K1*r2+R.K2*r2*r2)
F=R.H/2/math.tan(math.radians(c[5])/2); s=im.shape[1]/R.W; m=((X*F+[R.W/2,R.H/2])*s).astype(np.float32); o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC,borderValue=(60,60,60)); o[q[...,2]<.1]=60
st=1 if k>=20 else 5
for g in np.arange(math.ceil(z0/st)*st,z1,st): y=int((z1-g)*k); cv2.line(o,(0,y),(12,y),(0,255,255),1); cv2.putText(o,'%g'%g,(14,y+4),0,.4,(0,255,255),1)
for g in np.arange(math.ceil(min(a0,a1)/st)*st,max(a0,a1),st): x=int((g-a0)/(a1-a0)*nw); cv2.line(o,(x,nh-8),(x,nh),(0,255,255),1); cv2.putText(o,'%g'%g,(x-14,nh-10),0,.36,(0,255,255),1)
cv2.imwrite(out,o)
