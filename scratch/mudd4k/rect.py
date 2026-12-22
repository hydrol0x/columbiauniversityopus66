"""rectify a vertical plane of the world from film frames. plane: point p0 (x,y), direction yaw (deg) = along-wall to the right seen from outside; u0..u1 metres, z0..z1"""
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.path.insert(0,os.getcwd()+'/tools')
import film; v=film.v
OWN=S+'mudd4k/poses.json'
def cam(f,s):
    P=json.load(open(OWN)) if os.path.exists(OWN) else {}
    return P.get(f'{f}:{s}') or film.poses(f)[str(s)]
_c={}
def img(f,s):
    if (f,s) not in _c: film.lens(f); _c[f,s]=film.film(f,s)
    return _c[f,s]
def rect(f,s,p0,yaw,u0,u1,z0,z1,mm=5,grid=1.,c=None,label=True):
    c=c or cam(f,s); im=img(f,s); film.lens(f); film.size(3840,2160); a=np.radians(yaw); d=np.array([np.cos(a),np.sin(a),0])
    w=int((u1-u0)*1000/mm); h=int((z1-z0)*1000/mm); U,Z=np.meshgrid(u0+(np.arange(w)+.5)*mm/1000,z1-(np.arange(h)+.5)*mm/1000); X=np.array([p0[0],p0[1],0.])+U[...,None]*d+Z[...,None]*np.array([0,0,1.])
    uv,dep=v.project(X.reshape(-1,3),c); uv[dep<.2]=-99; m=(uv.reshape(h,w,2)-.5).astype(np.float32); o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    if grid:
        for k in np.arange(np.ceil(u0/grid)*grid,u1,grid): x=int((k-u0)*1000/mm); cv2.line(o,(x,0),(x,h),(0,255,255),1); cv2.putText(o,f'{k:g}',(x+2,h-6),0,.45,(0,255,255),1)
        for k in np.arange(np.ceil(z0/grid)*grid,z1,grid): y=int((z1-k)*1000/mm); cv2.line(o,(0,y),(w,y),(0,255,0),1); cv2.putText(o,f'{k:g}',(2,y-3),0,.45,(0,255,0),1)
    if label: cv2.putText(o,f'{f}:{s}',(6,22),0,.8,(0,0,0),4); cv2.putText(o,f'{f}:{s}',(6,22),0,.8,(255,255,0),2)
    return o
CX,CY,CR=42.41,170.72,6.10
def cyl(f,s,a0,a1,z0,z1,mm=6,R=CR,c=None,step=5.,cx=CX,cy=CY):
    c=c or cam(f,s); im=img(f,s); film.lens(f); film.size(3840,2160); L=R*np.radians(a1-a0); w=int(L*1000/mm); h=int((z1-z0)*1000/mm); A,Z=np.meshgrid(np.radians(a0)+(np.arange(w)+.5)*mm/1000/R,z1-(np.arange(h)+.5)*mm/1000); N=np.stack([np.cos(A),np.sin(A),0*A],-1); X=np.array([cx,cy,0.])+R*N+Z[...,None]*np.array([0,0,1.])
    uv,dep=v.project(X.reshape(-1,3),c); vis=((np.array(c[:3])-X)*N).sum(-1).ravel()>0; uv[(dep<.2)|~vis]=-99; m=(uv.reshape(h,w,2)-.5).astype(np.float32); o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    for k in np.arange(np.ceil(a0/step)*step,a1,step): x=int(np.radians(k-a0)*R*1000/mm); cv2.line(o,(x,0),(x,h),(0,255,255),1); cv2.putText(o,f'{k:g}',(x+2,h-6),0,.45,(0,255,255),1)
    for k in np.arange(np.ceil(z0*2)/2,z1,.5): y=int((z1-k)*1000/mm); cv2.line(o,(0,y),(w,y),(0,255,0),1); cv2.putText(o,f'{k:g}',(2,y-3),0,.45,(0,255,0),1)
    cv2.putText(o,f'{f}:{s}',(6,22),0,.8,(0,0,0),4); cv2.putText(o,f'{f}:{s}',(6,22),0,.8,(255,255,0),2); return o
