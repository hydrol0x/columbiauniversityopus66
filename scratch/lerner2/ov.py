import sys,json,glob,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
L=json.load(open(S+'refvid/lens.json'))
def lens(f): v.FOV,v.K1,v.K2=L.get(f,[55.5,-.08,.01]); v.W,v.H=3840,2160
def poses(f):
    P=json.load(open(S+f'refvid/{f}.poses.json'))
    for p in sorted(glob.glob(S+f'lerner2/x_{f}_*.json')): P.update(json.load(open(p)))
    if glob.glob(S+'lerner2/ba.json'): P.update(json.load(open(S+'lerner2/ba.json')).get(f,{}))
    return P
def film(f,s):
    lens(f); i=cv2.imread(f'{S}refvid/{f}/f_{int(s)//2+1:04d}.jpg'); i=i if i.shape[1]==3840 else cv2.resize(i,(3840,2160),interpolation=cv2.INTER_CUBIC); return v.undistort(i,v.FOV,v.K1)
def proj(f,s,p,cam=None): lens(f); c=cam if cam is not None else poses(f)[str(s)]; uv,d=v.project(np.array(p,float).reshape(-1,3),c); return uv,d
class Ov:
    def __init__(s,f,t,cam=None): s.f=f;s.t=str(t);s.cam=cam if cam is not None else poses(f)[str(t)]; s.im=film(f,t)
    def line(s,a,b,col=(0,0,255),w=2,n=24):
        P=np.linspace(a,b,n); uv,d=proj(s.f,s.t,P,s.cam)
        for k in range(n-1):
            if d[k]>.2 and d[k+1]>.2 and abs(uv[k]).max()<2e4 and abs(uv[k+1]).max()<2e4: cv2.line(s.im,tuple(int(q) for q in uv[k]),tuple(int(q) for q in uv[k+1]),col,w,cv2.LINE_AA)
    def pt(s,a,txt='',col=(0,255,255)):
        uv,d=proj(s.f,s.t,a,s.cam)
        if d[0]>.2: u=tuple(int(q) for q in np.clip(uv[0],-9999,9999)); cv2.circle(s.im,u,6,col,2); cv2.putText(s.im,txt,(u[0]+8,u[1]-6),0,.8,col,2)
    def save(s,o,box=None,W=1900,q=90):
        i=s.im
        if box: x,y,w,h=box; i=i[max(0,y):y+h,max(0,x):x+w]
        if i.shape[1]!=W: i=cv2.resize(i,(W,i.shape[0]*W//i.shape[1]),interpolation=cv2.INTER_AREA if i.shape[1]>W else cv2.INTER_CUBIC)
        cv2.imwrite(o,i,[1,q])
def ray(f,s,u,w,cam=None):
    lens(f); c=cam if cam is not None else poses(f)[str(s)]; F=v.focal(c[5]); r=np.array([(u-1920)/F,(w-1080)/F,1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),r/np.linalg.norm(r)
def on(f,s,u,w,axis,val,cam=None): p,r=ray(f,s,u,w,cam); t=(val-p[axis])/r[axis]; return np.round(p+r*t,2)
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2),np.round(t,1)
