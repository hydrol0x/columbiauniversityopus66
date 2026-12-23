import cv2,numpy as np
src=open('fit2.py').read().split('best=None')[0]; exec(src)
p=np.load('fit.npy'); h=np.append(p[:8],1.).reshape(3,3); r=p[8]
def ids(A,B):
    s=np.sqrt(.5); x=(A+B)*s; y=(A-B)*s; best=np.full(x.shape,-9.); I=np.zeros(x.shape,int); j0=np.floor((x+y)/(2*r))
    for n in range(-1,3):
        j=j0-n; i=-np.floor((y-j*r)); q=x-i-j*r; e=np.minimum(np.minimum(q,r-q),np.minimum((y-j*r+i),1-(y-j*r+i))); u=e>best; best=np.where(u,e,best); I=np.where(u,(i*1000+j)*2,I)
        i=np.floor((x-j*r-r)); q=y+i-j*r; f=x-j*r-r-i; e=np.minimum(np.minimum(q,r-q),np.minimum(f,1-f)); u=e>best; best=np.where(u,e,best); I=np.where(u,(i*1000+j)*2+1,I)
    return best,I
q=P@h[:,:2].T+h[:,2]; q=q[:,:2]/q[:,2:]; d,I=ids(q[:,0],q[:,1]); lin=lambda c:((c/255+.055)/1.055)**2.4; C=lin(a[yy[m],xx[m]][:,::-1])
F=d>.3; col=[];cen=[]
for k in np.unique(I[F]):
    z=(I==k)&F
    if z.sum()>25: col.append(np.median(C[z],0)); cen.append(q[z].mean(0))
col=np.array(col);cen=np.array(cen); print(len(col),'bricks; mean lin',col.mean(0).round(3),'srgb',(255*(1.055*col.mean(0)**(1/2.4)-.055)).round())
# remove smooth field
L=np.log(col); X=np.c_[np.ones(len(cen)),cen,cen**2,cen[:,0]*cen[:,1]]; fit=X@np.linalg.lstsq(X,L,rcond=None)[0]; e=L-fit; print('field range',(fit.max(0)-fit.min(0)).round(2)); print('per brick std log rgb',e.std(0).round(3),'lum',e.mean(1).std().round(3),'chroma r-b',(e[:,0]-e[:,2]).std().round(3),'r-g',(e[:,0]-e[:,1]).std().round(3))
print('sorted lum dev',np.sort(e.mean(1)).round(2)[::6])
# joint profile: mean of relative luminance against distance to joint
rel=C.mean(1); br=np.zeros(len(rel))
for k in np.unique(I): z=(I==k); f=z&(d>.3); br[z]=np.median(rel[f]) if f.sum()>10 else np.nan
rr=rel/br
for lo in np.arange(0,.5,.05): z=(d>=lo)&(d<lo+.05)&np.isfinite(rr); print(f'{lo*59:.1f} mm',np.mean(rr[z]).round(3))
z=np.isfinite(rr); w=(1-np.minimum(rr,1.05))[z]; print('lost light over area',w.mean().round(4))
