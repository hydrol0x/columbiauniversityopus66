import sys,json,numpy as np,cv2; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
def solve(P,uv,cam,it=1): c,k,r=v.fit(np.array(P,float),np.array(uv,float),np.array(cam,float),v.K1,False,iters=80); return c,r
B=v.basis
def cont(X0,X1,Z0,Z1,Y,ppm): h,w=int((Z1-Z0)*ppm),int((X1-X0)*ppm); j,i=np.meshgrid(np.arange(w),np.arange(h)); return np.stack([X0+(j+.5)/ppm,np.full(j.shape,Y,float),Z1-(i+.5)/ppm],-1)
def ortho(img,cam,P,k=1):   # img: raw frame scaled k; P: h,w,3 world points
    sh=P.shape[:2]; uv,z=v.project(P.reshape(-1,3),cam,v.K1); uv=uv.reshape(*sh,2); m=cv2.remap(img,(uv[...,0]*k-.5).astype(np.float32),(uv[...,1]*k-.5).astype(np.float32),cv2.INTER_CUBIC); m[z.reshape(sh)<.5]=0; return m
def grid(im,X0,Z1,ppm,g=1,lab=5):
    h,w=im.shape[:2]; im=im.copy()
    for x in range(int(np.ceil(X0/g)),int((X0+w/ppm)/g)+1):
        a=int((x*g-X0)*ppm); cv2.line(im,(a,0),(a,h),(0,255,255) if x%lab==0 else (0,130,130),1); 
        if x%lab==0 or g>1: cv2.putText(im,'%g'%(x*g),(a+2,11),0,.4,(0,255,0),1)
    for z in range(int(np.ceil((Z1-h/ppm)/g)),int(Z1/g)+1):
        a=int((Z1-z*g)*ppm); cv2.line(im,(0,a),(w,a),(0,255,255) if z%lab==0 else (0,130,130),1); cv2.putText(im,'%g'%(z*g),(2,a-2),0,.4,(0,255,0),1)
    return im
from scipy.optimize import least_squares
def solve2(P,uv,cam,fz=None,loss=1.5):
    P=np.array(P,float); uv=np.array(uv,float); c0=np.array(cam,float); ix=[0,1,2,3,4,6]
    def f(q):
        c=c0.copy(); c[ix]=q; p,z=v.project(P,c,v.K1); r=(p-uv).ravel(); return np.concatenate([r,[] if fz is None else [(q[2]-fz)*20]])
    s=least_squares(f,c0[ix],loss='soft_l1',f_scale=loss,x_scale=[1,1,1,1,1,1]); c=c0.copy(); c[ix]=s.x; p,_=v.project(P,c,v.K1); return c,(p-uv)
