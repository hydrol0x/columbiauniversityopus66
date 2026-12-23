import numpy as np, cv2, sys
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/hav2/lid.npy'); P=P[P[:,3]!=7]
def hm(x0,x1,y0,y1,z0,z1,c=.2,px=6,out='hm.jpg',grid=5,lab=True):
    k=(P[:,0]>=x0)&(P[:,0]<x1)&(P[:,1]>=y0)&(P[:,1]<y1); Q=P[k]; W=int((x1-x0)/c); H=int((y1-y0)/c); G=np.full((H,W),np.nan)
    ix=((Q[:,0]-x0)/c).astype(int).clip(0,W-1); iy=((y1-Q[:,1])/c).astype(int).clip(0,H-1); o=np.argsort(Q[:,2]); G[iy[o],ix[o]]=Q[o,2]
    # fill
    m=np.isnan(G); F=np.where(m,-1e9,G).astype(np.float32)
    for _ in range(3): D=cv2.dilate(F,np.ones((3,3))); F=np.where(F<-1e8,D,F)
    v=np.clip((F-z0)/(z1-z0),0,1); im=cv2.applyColorMap((v*255).astype(np.uint8),cv2.COLORMAP_TURBO).astype(np.float32); gy,gx=np.gradient(cv2.GaussianBlur(F,(0,0),.7),c); s=np.clip(.75+.35*(-gx+gy)/np.sqrt(1+gx*gx+gy*gy),.25,1.3); im=np.clip(im*s[...,None],0,255).astype(np.uint8); im=cv2.resize(im,None,fx=px,fy=px,interpolation=cv2.INTER_NEAREST)
    for x in np.arange(np.ceil(x0/grid)*grid,x1,grid): X=int((x-x0)/c*px); cv2.line(im,(X,0),(X,im.shape[0]),(255,255,255),1); cv2.putText(im,f'{x:g}',(X+2,12),0,.4,(255,255,255),1)
    for y in np.arange(np.ceil(y0/grid)*grid,y1,grid): Y=int((y1-y)/c*px); cv2.line(im,(0,Y),(im.shape[1],Y),(255,255,255),1); cv2.putText(im,f'{y:g}',(2,Y-2),0,.4,(255,255,255),1)
    if lab:
        for x in np.arange(x0+grid/2,x1,grid/2):
            for y in np.arange(y0+grid/2,y1,grid/2):
                a=F[int((y1-y)/c),int((x-x0)/c)]
                if a>0: cv2.putText(im,f'{a:.1f}',(int((x-x0)/c*px)-12,int((y1-y)/c*px)+4),0,.36,(0,0,0),2); cv2.putText(im,f'{a:.1f}',(int((x-x0)/c*px)-12,int((y1-y)/c*px)+4),0,.36,(255,255,255),1)
    cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/hav2/c/'+out,im)
if __name__=='__main__':
    hm(-122,-50,70,140,62,83,.25,7,'hm_all.jpg')
    hm(-122,-92,97,138,66,83,.2,9,'hm_ch.jpg',2.)
