import numpy as np,cv2
fr=lambda x:x-np.floor(x)
def h12(x,y):
    q=[fr(x*.1031),fr(y*.1031),fr(x*.1031)]; d=q[0]*(q[1]+33.33)+q[1]*(q[2]+33.33)+q[2]*(q[0]+33.33); q=[a+d for a in q]; return fr((q[0]+q[1])*q[2])
def vn(x,y):
    i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f=f*f*(3-2*f); g=g*g*(3-2*g); return (h12(i,j)*(1-f)+h12(i+1,j)*f)*(1-g)+(h12(i,j+1)*(1-f)+h12(i+1,j+1)*f)*g
sat=lambda x:np.clip(x,0,1)
def tree(px_,py_,seed,px,N=8,l=.30,w=.016,dl=.76,dw=.62,t0=.42,t1=.22):
    c=np.zeros_like(px_); x=px_+(vn(px_*5+seed,py_*5+seed)-.5)*.10*py_; y=py_+(vn(x*6+seed+9,py_*6+seed+9)-.5)*.06
    for i in range(N):
        d=np.hypot(x,y-np.clip(y,0,l)); a=w*(1-.35*sat(y/l)); c=np.maximum(c,sat((a-d)/px+.5)*sat(a/px*2.5)); y=y-l; x=x+(h12(np.full_like(x,seed),np.full_like(x,i))-.5)*.04; s=np.sign(x); x=np.abs(x); t=t0+t1*h12(np.full_like(x,seed+3.),i*2.+s); cs,sn=np.cos(t),np.sin(t); x,y=cs*x-sn*y,sn*x+cs*y; l*=dl; w*=dw
    return c
Y,X=np.mgrid[0:460,0:600]; ims=[]
for seed in (0,7.3,14.6,21.9): ims.append(255-200*tree((X-300)/400,(440-Y)/400,seed,.0028))
cv2.imwrite('z.jpg',np.hstack(ims))
