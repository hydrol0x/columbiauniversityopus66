import cv2,numpy as np
from scipy.optimize import minimize
a=cv2.imread('21926v.jpg').astype(np.float32)
A=[(198.6,598.6),(198.6,607.9),(198.6,617.1),(198.6,626.9),(197.9,637.9),(197.1,649.3),(197.9,661.1),(197.1,672.9)]
B=[(134.3,597.4),(131.4,607.1),(131.1,617.1),(129.3,627.1),(127.1,637.9),(125,649.3),(122.6,660.7),(119.7,673.6)]
C=[(67.1,597.1),(64.3,605.7),(61.4,616.4),(57.6,626.9),(53.3,638.3),(49,649.7),(45.4,661.4),(40.7,673.6)]
src=[];dst=[]
for n,L in enumerate((A,B,C)):
    for m,p in enumerate(L): src.append((n,m)); dst.append(p)     # n across (L sqrt2), m along (W sqrt2)
H,_=cv2.findHomography(np.float32(src),np.float32(dst)); q=cv2.perspectiveTransform(np.float32(src)[None],H)[0]; print('rms px',np.sqrt(((q-np.float32(dst))**2).sum(1).mean()))
# rectify in lattice units: x across 0..2.2, y along
def rect(H,sx=300,sy=90,n0=-.35,n1=2.6,m0=-3,m1=7.5):
    X,Y=np.meshgrid(np.arange(n0,n1,1/sx),np.arange(m0,m1,1/sy)); p=cv2.perspectiveTransform(np.stack([X,Y],-1).reshape(-1,1,2).astype(np.float32),H).reshape(X.shape+(2,)); return cv2.remap(a,p[...,0],p[...,1],cv2.INTER_LANCZOS4)
np.save('H.npy',H); r=rect(H); cv2.imwrite('r0.jpg',r); print(r.shape)
