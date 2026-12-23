"""ort.py OUT VIEW ax ay cx cy depth x0 x1 z0 z1 ppm : film rectified on a wall (from a to c seen from outside, left to right), depth into the building; grid each metre
   ort.py OUT VIEW floor x0 x1 y0 y1 z ppm"""
import sys,os,numpy as np,cv2,json
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
def cam(q):
    f,s=q.split(':'); 
    p=S+'chapel4k/poses.json'; P=json.load(open(p)) if os.path.exists(p) else {}
    if q in P: return P[q]
    return F.cam(f,str(int(s)//2*2))
def img(q):
    f,s=q.split(':'); F.lens(f); p=S+'chapel4k/poses.json'; P=json.load(open(p)) if os.path.exists(p) else {}
    if q in P:
        c=P[q]; F.size(3840,2160); i=cv2.imread(f'{F.REF}{f}/f_{int(s)//2+1:04d}.jpg') ; return cv2.resize(i,(3840,2160)) if i.shape[1]!=3840 else i
    return F.film(f,str(int(s)//2*2))
def ortho(q,O,X,Z,w,h,ppm,grid=True,x0=0,z0=0):
    u=img(q); F.size(3840,2160); c=cam(q); gx,gz=np.meshgrid(x0+(np.arange(w)+.5)/ppm,z0+(h-np.arange(h)-.5)/ppm); P=O+gx.reshape(-1,1)*X+gz.reshape(-1,1)*Z
    uv,d=v.project(P,c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); m[(d<=0).reshape(h,w)]=-9; o=cv2.remap(u,m[...,0],m[...,1],cv2.INTER_CUBIC,borderValue=(60,60,60))
    if grid:
        for k in range(int(np.ceil(x0)),int(x0+w/ppm)+1): x=int((k-x0)*ppm); cv2.line(o,(x,0),(x,h),(0,255,255),1); cv2.putText(o,str(k),(x+3,14),0,.5,(0,255,0),2)
        for k in range(int(np.ceil(z0)),int(z0+h/ppm)+1): y=int(h-(k-z0)*ppm); cv2.line(o,(0,y),(w,y),(0,255,255),1); cv2.putText(o,str(k),(3,y-3),0,.5,(0,255,0),2)
    return o
def wall(q,a,c,d,x0,x1,z0,z1,ppm,grid=True):
    a=np.array(a,float); c=np.array(c,float); X=(c-a)/np.linalg.norm(c-a); n=np.array([-X[1],X[0]]); O=np.array([*(a+n*d),0]); return ortho(q,O,np.array([*X,0]),np.array([0,0,1.]),int((x1-x0)*ppm),int((z1-z0)*ppm),ppm,grid,x0,z0)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[2]=='floor': x0,x1,y0,y1,z,ppm=map(float,a[3:]); o=ortho(a[1],np.array([0,0,z]),np.array([1.,0,0]),np.array([0,1.,0]),int((x1-x0)*ppm),int((y1-y0)*ppm),ppm,True,x0,y0)
    else: ax,ay,cx,cy,d,x0,x1,z0,z1,ppm=map(float,a[2:]); o=wall(a[1],(ax,ay),(cx,cy),d,x0,x1,z0,z1,ppm)
    cv2.imwrite(a[0],o,[1,92])
