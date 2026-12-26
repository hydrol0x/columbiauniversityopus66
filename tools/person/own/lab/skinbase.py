# what all own heads begin from: the mean skin of side A's six, without their hair, in measures of each one's tone; one of their pores
from model import *
def push(x,w,levels=9):
    """fill by a pyramid: x H x W x C, w H x W (0..1); where w is 0 a smooth continuation"""
    X=[x*w[...,None]]; W=[w]; 
    for _ in range(levels):
        if min(W[-1].shape)<4: break
        X.append(cv2.pyrDown(X[-1])); W.append(cv2.pyrDown(W[-1])); X[-1]=X[-1].reshape(W[-1].shape+(-1,))
    o=X[-1]/np.maximum(W[-1],1e-6)[...,None]
    for a,b in zip(X[-2::-1],W[-2::-1]):
        u=cv2.resize(o,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR).reshape(b.shape+(-1,)); u=cv2.GaussianBlur(u,(0,0),1.).reshape(b.shape+(-1,)); q=np.clip(b*1.0,0,1)[...,None]; o=a/np.maximum(b,1e-6)[...,None]*q+u*(1-q)
    return o
def region(name,size):
    """how much each pixel of the picture belongs to a group of corners"""
    tri,b=sheet(size); g=G(); v=(g.G[name] if isinstance(name,str) else name).astype('f4'); o=np.zeros(tri.shape,'f4'); on=tri>=0; o[on]=(v[g.T[tri[on]]]*b[on]).sum(1); return o
def places(V,size):
    tri,b=sheet(size); on=tri>=0; o=np.zeros(tri.shape+(3,),'f4'); o[on]=np.einsum('nkj,nk->nj',V[G().T[tri[on]]],b[on]); return o,on
def make(size=1024):
    f=L+'w/base%d.npz'%size
    if os.path.exists(f): z=np.load(f); return z['a'],z['tone'],z['pore'],z['nrm'],z['thin']
    import json; g=G(); P,on=places(g.V0,size); out=[]; tones=[]; N=[]; H=[]
    for n in ('arjun','jiwon','kwame','rosa','samira','tobin'):
        c=lin(cv2.resize(cv2.imread(FA+n+'_c.jpg')[...,::-1],(size,size),interpolation=cv2.INTER_AREA)/255.); t=Bin(FA+n+'.bin').look[0]; tones.append(t); h=cv2.resize(cv2.imread(FA+n+'_h.jpg',0),(size,size),interpolation=cv2.INTER_AREA)/255.; nn=cv2.resize(cv2.imread(FA+n+'_n.jpg'),(size,size),interpolation=cv2.INTER_AREA)
        scalp=(nn[...,0]>160)&((P[...,1]>.333)|(np.abs(P[...,0])>.058)|(P[...,2]<.05))&(region("ears",size)<.5); w=1-cv2.GaussianBlur(cv2.dilate(scalp.astype('f4'),np.ones((9,9))),(0,0),2); w[~on]=0; l=np.log(np.maximum(c,1e-4))-np.log(t); l=push(l,(w>.9)*1.); out.append(l); N.append(nn); H.append(h)
    print(np.array(tones).round(3)); a=np.mean(out,0); d=out[1]-cv2.GaussianBlur(out[1],(0,0),2.5); np.savez(f,a=a.astype('f4'),tone=np.array(tones),pore=d.astype('f4'),nrm=N[1],thin=np.mean(H,0).astype('f4')); return make(size)
if __name__=='__main__':
    a,t,p,n,h=make(1024); im=srgb(np.exp(a)*t[5]); im2=srgb(np.exp(a+p)*t[2]); cv2.imwrite(L+'v.jpg',np.hstack([b8(im)[...,::-1],b8(im2)[...,::-1],n]))
