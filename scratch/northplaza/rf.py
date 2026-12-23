# film ground from above: rf.py OUT SEC x0 y0 x1 y1 px z [tag]
import sys; from ov import *
out,sec=sys.argv[1:3]; x0,y0,x1,y1,s,z=map(float,sys.argv[3:9]); tag=sys.argv[9] if len(sys.argv)>9 else 'film'
W=int((y1-y0)*s); H=int((x1-x0)*s); Y,X=np.meshgrid(y0+(np.arange(W)+.5)/s,x0+(np.arange(H)+.5)/s); o,B=basis(sec); q=(np.stack([X,Y,np.full_like(X,z)],-1).reshape(-1,3)-o)@B.T; u=(1920+F4*q[:,0]/q[:,2]).astype(np.float32); w=(1080+F4*q[:,1]/q[:,2]).astype(np.float32); u[q[:,2]<.1]=-1
r=cv2.remap(cv2.imread(f'k4/tour_{sec}_{tag}.jpg'),u.reshape(H,W),w.reshape(H,W),cv2.INTER_CUBIC,borderValue=(60,0,60)); st=1 if s<250 else .25
for g in np.arange(np.ceil(y0/st)*st,y1,st): a=int((g-y0)*s); cv2.line(r,(a,0),(a,8),(0,255,255),1); cv2.putText(r,f'{g:g}',(a+2,18),0,.4,(0,255,255),1)
for g in np.arange(np.ceil(x0/st)*st,x1,st): b=int((g-x0)*s); cv2.line(r,(0,b),(8,b),(0,255,255),1); cv2.putText(r,f'{g:g}',(10,b+4),0,.4,(0,255,255),1)
cv2.imwrite(out,r)
