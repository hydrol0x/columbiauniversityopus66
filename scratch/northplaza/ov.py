import sys,cv2,numpy as np
from ray import *
def basis(s):
    c=F4P.get(str(s)) or PT[str(s)]; return np.array(c[:3]),v.basis(c[3],c[4],c[6])
def proj(s,p):
    o,B=basis(s); q=B@(np.array(p,float)-o); return None if q[2]<.15 else (1920+F4*q[0]/q[2],1080+F4*q[1]/q[2])
def draw(im,s,P,col,close=False):
    pts=[]
    for a,b in zip(P,P[1:]+([P[0]] if close else [])):
        a,b=np.array(a,float),np.array(b,float); last=None
        for t in np.linspace(0,1,40):
            q=proj(s,a+(b-a)*t)
            if q and last and max(map(abs,q))<9000 and max(map(abs,last))<9000: cv2.line(im,tuple(map(int,last)),tuple(map(int,q)),col,2,cv2.LINE_AA)
            last=q
def shot(sec,polys,crop,scale=1.,tag='film'):
    im=cv2.imread(f'k4/tour_{sec}_{tag}.jpg')
    for P,c in polys: draw(im,sec,list(P),c)
    x0,y0,x1,y1=crop; im=cv2.resize(im[y0:y1,x0:x1],None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC); cv2.putText(im,str(sec),(6,24),0,.8,(0,255,255),2); return im
def stack(ims,w=900): return np.vstack([cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1]))) for i in ims])
