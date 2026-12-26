# the colour of arms and neck in each body's own picture, linear light: what a wanted tone has to be divided by
import sys; sys.path.insert(0,'/work/face/engine/tree/tools/person'); sys.argv=['x']
from bodies import *
import numpy as np
from PIL import Image
import inspect
E=everybody(); R='/work/face/engine/people/assets/person/'
import os
lin=lambda c: np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
for b,(J,up,P,pics) in enumerate(E):
    p=P['hands']; n=pics[p['layer']]; f=[q for q in (R+n+'_c.jpg',R+n) if os.path.exists(q)]
    if not f: print(b,NAMES[b],n,'no picture'); continue
    im=np.asarray(Image.open(f[0]).convert('RGB'))/255.; d=p['r'][0][0]; uv=d['uv']/65535.; h,w=im.shape[:2]; c=lin(im[np.minimum(h-1,(uv[:,1]*h).astype(int)),np.minimum(w-1,(uv[:,0]*w).astype(int))]); z=d['p'][:,2]; y=np.abs(d['p'][:,1])
    neck=(z>J[4][2]-.03)&(y<.09); arm=(y>.2)&(z>.9)&(z<1.35); print(b,NAMES[b],n,'neck',np.round(np.median(c[neck],0),3) if neck.any() else None,'arm',np.round(np.median(c[arm],0),3) if arm.any() else None)
