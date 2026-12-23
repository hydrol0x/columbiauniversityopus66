from pnp import *; import cv2
P=[(-54.42,-195.95,55.79),(-60.32,-205.6,60.13),(-69.6,-205.6,60.13),(-60.32,-205.6,55.5),(-54.42,-241.82,55.79)]
k=1/.76923; N=lambda x,y:(x*k,400+y*k)
c=solve('drone2:566',P,[N(240,660),N(488,297),N(908,268),N(497,543),N(47,449)])
a=proj([(-54.9+.2,-196.43+.35,z) for z in (43.49,45,50.49)],c); print(a)
im=cv2.imread(S+'halls/r/v1.jpg'); print(im.shape)
# column axis in v1 px (crop origin 230,1700): top (290,0)->(355,650) of 660 px montage
sc=im.shape[0]/660; g=cv2.cvtColor(im,6).astype(float)
for off in (-30,-15,0,15,30):
    p0=np.array([290+off,20])*sc; p1=np.array([350+off,640])*sc; n=800; t=np.linspace(0,1,n); q=p0+(p1-p0)*t[:,None]; s=cv2.remap(g.astype(np.float32),q[:,0].astype(np.float32)[None],q[:,1].astype(np.float32)[None],1)[0]
    s=s-cv2.GaussianBlur(s[None],(0,0),25)[0]; f=np.abs(np.fft.rfft(s*np.hanning(n))); i=np.argsort(f[5:120])[::-1][:4]+5; print(off,i,f[i].round())
z=lambda y:None
for y in (1700+20*400/660,1700+640*400/660):
    # height on the front of the column at that row
    lo,hi=30,56
    for _ in range(40):
        m=(lo+hi)/2; v0=proj([(-54.9+.2,-196.43+.35,m)],c)[0][1]
        lo,hi=(m,hi) if v0>y else (lo,m)
    print(y,round(m,2))
