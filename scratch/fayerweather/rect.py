# rect.py CAMJSON CROP x0 y0 k side(E/EC/S/N/W/WC) a0 a1 h0 h1 ppm OUT : rectify super-resolved crop onto wall, heights above 47.22; grid lines each metre
import sys,json,numpy as np; from pnp import *; from PIL import Image,ImageDraw; from scipy.ndimage import map_coordinates
cam=json.load(open(sys.argv[1])); im=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float); x0,y0,k=map(float,sys.argv[3:6]); sd=sys.argv[6]; a0,a1,h0,h1,ppm=map(float,sys.argv[7:12])
A=np.arange(a0,a1,1/ppm); H=np.arange(h1,h0,-1/ppm); a,h=np.meshgrid(A,H); val={'E':117.78,'EC':118.2,'S':17.17,'N':63.46,'W':100.65,'WC':100.09}[sd]
X=np.stack([np.full(a.shape,val),a,h+47.22],-1) if sd[0] in 'EW' else np.stack([a,np.full(a.shape,val),h+47.22],-1)
uv=v.project(X.reshape(-1,3),cam,v.K1)[0]; u=((uv[:,0]-x0)*k).reshape(a.shape); w=((uv[:,1]-y0)*k).reshape(a.shape)
o=np.stack([map_coordinates(im[...,c],[w,u],order=1,mode='constant') for c in range(3)],-1); 
if sd[0] in 'WN': o=o[:,::-1]; 
im=Image.fromarray(o.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
for t in range(int(np.ceil(a0)),int(a1)+1): p=(t-a0)*ppm; p=im.width-p if sd[0] in 'WN' else p; d.line([(p,0),(p,8 if t%5 else 16)],fill=(255,255,0)); (t%5==0) and d.text((p+2,8),str(t),fill=(255,255,0))
for t in range(int(np.ceil(h0)),int(h1)+1): p=(h1-t)*ppm; d.line([(0,p),(8 if t%5 else 16,p)],fill=(255,255,0)); d.text((10,p-5),str(t),fill=(255,255,0))
im.save(sys.argv[12],quality=93); print(im.size)
