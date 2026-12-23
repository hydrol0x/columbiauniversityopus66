# orth.py OUT FRAME(A|B|C|tour:SEC) Y x0 x1 z0 z1 pxpm : facade square on seen from the north (east on the left), ruler in metres
import sys,os,json,cv2,numpy as np; L='/tmp/claude-0/s/948675706019/scratchpad/butler4k_l/'; sys.path.insert(0,L)
from ba4 import R
SRC={'A':'drone1/8','B':'drone2/11','C':'drone2/12'}
def cam(f):
    if f in SRC: c=json.load(open(L+'ba.json'))[f]; a,b=SRC[f].split('/'); return cv2.imread(f'{L}../refvid/{a}/f_{int(b):04d}.jpg'),np.array(c[:6]),c[6],c[7],c[8]
    P=json.load(open(L+'../refvid/tour.poses.json')); my=json.load(open(L+'cams_my.json')) if os.path.exists(L+'cams_my.json') else {}; s=f.split(':')[1]; c=my.get(f) or P[s]; i=cv2.imread(f'{L}f/tour_{s}.png'); return i,np.array([*c[:5],c[6]]),1080/np.tan(np.radians(c[5]/2)),0,0
def proj(P,c,f,k,k2=0): q=(P-c[:3])@R(*c[3:6]).T; xy=q[:,:2]/np.maximum(q[:,2:],1e-3); r2=(xy**2).sum(1,keepdims=True); return xy*(1+k*r2+k2*r2*r2)*f+[1920,1080]
def ortho(f,Y,x0,x1,z0,z1,m,src=None):
    i,c,fo,k,k2=cam(f); i=i if src is None else src; w=int((x1-x0)*m); h=int((z1-z0)*m); u,v=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5); X=x1-u/m; Z=z1-v/m; P=np.stack([X.ravel(),np.full(w*h,Y),Z.ravel()],1); q=proj(P,c,fo,k,k2).reshape(h,w,2).astype(np.float32)-.5
    return cv2.remap(i,q[...,0],q[...,1],cv2.INTER_CUBIC)
def ruler(o,x1,z1,m,st=1.):
    h,w=o.shape[:2]
    a=np.ceil((x1-w/m)/st)*st
    while a<x1: u=int((x1-a)*m); cv2.line(o,(u,0),(u,14),(0,255,255),1); cv2.putText(o,'%g'%round(a,2),(u+2,12),0,.4,(0,255,255),1); a+=st
    a=np.ceil((z1-h/m)/st)*st
    while a<z1: v=int((z1-a)*m); cv2.line(o,(0,v),(14,v),(0,255,255),1); cv2.putText(o,'%g'%round(a,2),(2,v-2),0,.4,(0,255,255),1); a+=st
    return o
if __name__=='__main__':
    o,f,Y,x0,x1,z0,z1,m=sys.argv[1:9]; Y,x0,x1,z0,z1,m=map(float,(Y,x0,x1,z0,z1,m)); st=float(sys.argv[9]) if len(sys.argv)>9 else 1; r=ortho(f,Y,x0,x1,z0,z1,m); cv2.imwrite(o,ruler(r,x1,z1,m,st),[1,94])
