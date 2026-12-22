import cv2,numpy as np
from scipy.optimize import minimize, least_squares
from scipy.ndimage import map_coordinates
cv2.setNumThreads(2)
a=cv2.imread('21926v.jpg').astype(np.float32); g=np.log(a.mean(-1)+8); g=g-cv2.GaussianBlur(g,(0,0),4); 
H=np.load('H.npy')
yy,xx=np.mgrid[560:683,0:222]; m=~((xx<62)&(yy<592)|(xx<34)&(yy<566)); P=np.stack([xx[m],yy[m]],-1).astype(np.float64); G=g[yy[m],xx[m]]; G=(G-G.mean())/G.std()
def joint(A,B,r,w):    # A across in units of W, B along; distance to nearest joint in units of W ; bricks W=1, L=r
    s=np.sqrt(.5); x=(A+B)*s; y=(A-B)*s     # brick axes
    best=np.full(x.shape,-9.)
    j0=np.floor((x+y)/(2*r))
    for n in range(-1,3):
        j=j0-n
        i=-np.floor((y-j*r)); q=x-i-j*r; e=np.minimum(np.minimum(q,r-q),np.minimum((y-j*r+i),1-(y-j*r+i))); best=np.maximum(best,e)
        i=np.floor((x-j*r-r)); q=y+i-j*r; f=x-j*r-r-i; e=np.minimum(np.minimum(q,r-q),np.minimum(f,1-f)); best=np.maximum(best,e)
    return best
def pred(p):
    h=np.append(p[:8],1.).reshape(3,3); q=P@h[:,:2].T+h[:,2]; q=q[:,:2]/q[:,2:]; d=joint(q[:,0],q[:,1],p[8],0); return d
def cost(p,w=.1):
    d=pred(p); s=-np.exp(-(np.maximum(d,0)/w)**2); s=(s-s.mean())/(s.std()+1e-6); return -float((s*G).mean())
best=None
for sh in (0,1,2,-1):
    for r in (3.3,3.5,3.7):
        # lattice units (n,m) -> metric: across = n*r*sqrt2, along = (m+sh*n)*sqrt2 ; direction sign of along either way
        for sg in (1,-1):
            M=np.array([[r*2**.5,0,0],[sg*sh*2**.5,sg*2**.5,0],[0,0,1]])@np.linalg.inv(H); M/=M[2,2]
            for ph in np.arange(0,1,.125):
              for pa in np.arange(0,1,.125):
                Q=np.array([[1,0,pa*r*2**.5],[0,1,ph*2**.5],[0,0,1]])@M; Q/=Q[2,2]; p=np.append(Q.reshape(-1)[:8],r); c=cost(p,.2)
                if best is None or c<best[0]: best=(c,p,sh,r,sg)
print(best[0],best[2:])
p=best[1]; sc=np.array([.02,.02,2,.02,.02,2,1e-4,1e-4,.2])
for w in (.25,.18,.12,.08,.06):
    f=lambda z:cost(p+z*sc,w); o=minimize(f,np.zeros(9),method='Powell',options=dict(maxiter=6,xtol=1e-3)); o=minimize(f,o.x,method='Nelder-Mead',options=dict(maxiter=1500,initial_simplex=np.vstack([o.x,o.x+np.eye(9)*.15]))); p=p+o.x*sc; print(w,o.fun,p[8])
np.save('fit.npy',p)
h=np.append(p[:8],1.).reshape(3,3); hi=np.linalg.inv(h); k=70
c=(np.array([110,630,1.])@h.T); c=c[:2]/c[2]; X,Y=np.meshgrid(c[0]+np.arange(-7,7,1/k),c[1]+np.arange(-6.5,6.5,1/k)); q=np.stack([X,Y,np.ones_like(X)],-1)@hi.T; q=(q[...,:2]/q[...,2:]).astype(np.float32); R=cv2.remap(a,q[...,0],q[...,1],cv2.INTER_LANCZOS4,borderValue=(0,0,0)); d=joint(X,Y,p[8],0); R2=R.copy(); R2[d<.02]=(0,255,255); cv2.imwrite('r1.png',np.clip(np.hstack([R,R2]),0,255).astype(np.uint8))
