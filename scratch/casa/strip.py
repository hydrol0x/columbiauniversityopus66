import numpy as np, cv2, rect, sys
def strip(name,s0,s1,z0,z1,ppm,rows,x=149.15,gam=.8):
    n=(s1-s0)/rows; I=[]
    for r in range(rows):
        rect.rect('_t.png',s0+r*n,s0+(r+1)*n,z0,z1,ppm,x=x,grid=False,gam=gam); im=cv2.imread('_t.png'); 
        for a in np.arange(np.ceil((s0+r*n)),s0+(r+1)*n,1): X=int((a-s0-r*n)*ppm); cv2.line(im,(X,0),(X,14),(0,0,255),1); cv2.putText(im,f'{a:g}',(X+2,14),0,.45,(0,0,255),1)
        I.append(im); I.append(np.full((6,im.shape[1],3),(0,200,255),np.uint8))
    m=min(i.shape[1] for i in I); cv2.imwrite(name,np.concatenate([i[:,:m] for i in I]))
strip('frz.jpg',0,16,52.2,53.0,200,2)
strip('frz2.jpg',0,16,52.2,53.0,320,4,gam=.6)
strip('cor.jpg',0,12,64.1,66.9,170,2,gam=.7)
