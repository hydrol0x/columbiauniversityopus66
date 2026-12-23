# lit preview: prev.py out.jpg texdir layer mm_tile [kr kg kb]
import cv2,sys,glob,numpy as np
out,d,i,T=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]);k=np.array([float(x) for x in sys.argv[5:8]] or [1,1,1])
f=glob.glob(f'{d}/{i:02d}_*_c.jpg')[0];R=lambda s:cv2.imread(f.replace('_c.jpg',s))[...,::-1].astype(np.float32)/255
c=R('_c.jpg');n=R('_n.jpg');h=R('_h.jpg')[...,0];lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)*k
x,y=n[...,0]*2-1,n[...,1]*2-1;z=np.sqrt(np.maximum(.05,1-x*x-y*y));L=np.array([-.5,.45,.74]);L/=np.linalg.norm(L)
s=np.clip(x*L[0]+y*L[1]+z*L[2],0,1)*2.2+.9*(.5+.5*y)*1.;im=lin*s[...,None]*1.0
im=np.clip(im/(1+im*.4),0,1)**(1/2.2);im=(im[...,::-1]*255).astype(np.uint8)
a=cv2.resize(im,(900,900),interpolation=cv2.INTER_AREA);b=im[700:1600,700:1600]
cv2.imwrite(out,np.concatenate([a,b],1),[1,90])
