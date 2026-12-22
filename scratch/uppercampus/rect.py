# rect.py OUT z x0 y0 x1 y1 ppm SEC... : video frames laid flat on the plane z, blended into one plan (nearest frame wins), with a metre grid
import sys; sys.path.insert(0,'tools'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uppercampus')
import cv2,numpy as np,math,json,os
import video_match as V
SP='/tmp/claude-0/s/948675706019/scratchpad'; pic=lambda s: cv2.imread(f'{SP}/all/f_{int(s)//2+1:04d}.jpg')
out=sys.argv[1]; z,x0,y0,x1,y1,ppm=map(float,sys.argv[2:8]); P=json.load(open(os.environ['POSES']))
W,H=int((x1-x0)*ppm),int((y1-y0)*ppm); gx,gy=np.meshgrid(x0+(np.arange(W)+.5)/ppm,y1-(np.arange(H)+.5)/ppm); Q=np.stack([gx.ravel(),gy.ravel(),np.full(W*H,z)],1)
best=np.full((H,W),1e9,np.float32); im=np.zeros((H,W,3),np.uint8)
for s in sys.argv[8:]:
    c=np.array(P[s]); f=V.undistort(pic(s),V.FOV,V.K1); uv,d=V.project(Q,c); m=uv.reshape(H,W,2).astype(np.float32); d=d.reshape(H,W)
    g=cv2.remap(f,m[...,0],m[...,1],cv2.INTER_CUBIC); ok=(d>.5)&(m[...,0]>2)&(m[...,0]<637)&(m[...,1]>2)&(m[...,1]<357); ok&=~((m[...,0]>560)&(m[...,1]<30)); q=ok&(d<best)&(d<22); im[q]=g[q]; best[q]=d[q]
    u,v=int((c[0]-x0)*ppm),int((y1-c[1])*ppm); cv2.circle(im,(u,v),4,(0,0,255),-1); cv2.putText(im,s,(u+5,v),0,.4,(0,0,255),1)
st=1 if ppm>=16 else 2
for g in np.arange(math.ceil(x0),x1,st): u=min(W-1,int((g-x0)*ppm)); im[::4,u]=255; cv2.putText(im,'%g'%g,(u+1,10),0,.35,(0,255,0),1)
for g in np.arange(math.ceil(y0),y1,st): v=min(H-1,int((y1-g)*ppm)); im[v,::4]=255; cv2.putText(im,'%g'%g,(1,v-1),0,.35,(0,255,0),1)
cv2.imwrite(out,im)
