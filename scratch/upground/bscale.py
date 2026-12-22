# scale of the rectified herringbone per frame: chevron pitch along the rows should be .0884 m
import sys; from hs import *
def scale(s,ppm=160):
    c=list(P[str(s)]); u=cv2.cvtColor(und(img(s)),cv2.COLOR_BGR2GRAY).astype(np.float32); y=np.radians(c[3]); f=np.array([np.cos(y),np.sin(y)]); best=[]
    for d in (4.6,5.6,6.8):
        for l in (-1.2,0,1.2):
            q=np.array(c[:2])+f*d+np.array([-f[1],f[0]])*l; z=float(zat([[q[0]]],[[q[1]]])[0,0]); n=192; g=(np.arange(n)-n/2)/ppm
            X,Y=np.meshgrid(q[0]+g,q[1]-g); D=np.stack([X-c[0],Y-c[1],np.full_like(X,z-c[2])],-1)@v.basis(c[3],c[4],c[6]).T
            U=1920+D[...,0]/D[...,2]*v.focal(c[5]); V=1080+D[...,1]/D[...,2]*v.focal(c[5])
            if (D[...,2]<.3).any() or U.min()<0 or U.max()>3839 or V.max()>2159: continue
            p=cv2.remap(u,U.astype(np.float32),V.astype(np.float32),cv2.INTER_LINEAR); p=p-cv2.GaussianBlur(p,(0,0),12); w=np.hanning(n); F=np.abs(np.fft.fftshift(np.fft.fft2(p*w[:,None]*w[None],(768,768)))); fx=np.fft.fftshift(np.fft.fftfreq(768,1/ppm)); R=F.copy()
            # herringbone axis-aligned to x or y: strong peaks at pitch .0884 along the row direction (E-W or N-S)
            for ax in (0,1):
                pr=F[384-14:384+15,:].max(0) if ax==0 else F[:,384-14:384+15].max(1); k=(fx>6.5)&(fx<15); i=np.argmax(pr[k]); best.append((pr[k][i]/np.median(pr[k]),1/fx[k][i]/.0884,ax))
    best.sort(reverse=True); return best[:4]
if __name__=='__main__':
    for s in map(int,sys.argv[1:]):
        if str(s) in P: b=scale(s); print(s,'h %.2f'%(P[str(s)][2]-float(zat([[P[str(s)][0]]],[[P[str(s)][1]]])[0,0])),' '.join('%.2f(%.1f,%s)'%(x[1],x[0],'xy'[x[2]]) for x in b))
