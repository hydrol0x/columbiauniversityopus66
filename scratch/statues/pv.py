"""orthographic quick look along +y at the two new volumes, beside the film crop"""
import sys,time,numpy as np,cv2
from stublib import *
import b_statues as B
def depth(G):
    s=G.f<0; hit=s.any(1); d=s.argmax(1); return hit,G.lo[1]+G.h*d
def shade(G,mppx):
    hit,d=depth(G); gx=np.gradient(d,G.h,axis=0); gz=np.gradient(d,G.h,axis=1); n=np.stack([gx,-np.ones_like(d),gz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); L=np.array([-.4,-.55,.75]); L/=np.linalg.norm(L); v=np.where(hit,60+170*np.clip(n@L,0,1),0).astype(np.uint8); im=v.T[::-1]; k=G.h/mppx; return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
t=time.time(); which=sys.argv[1]
if which=='bel': G=B.belle_volume(.06); im=shade(G,.0652/5); a=cv2.imread('bl.jpg')[:,:900]
else: G=B.points_volume(.03); im=shade(G,.0255/7*1.0); a=cv2.imread('pt.jpg')[:,:840]
im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR); h=max(len(im),len(a)); pad=lambda q: cv2.copyMakeBorder(q,0,h-len(q),0,0,cv2.BORDER_CONSTANT); cv2.imwrite('pv_%s.jpg'%which,np.hstack([pad(im),pad(a)])); print(im.shape,round(time.time()-t,1))
