import re,json,cv2,numpy as np,sys,math
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools')
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/'
def stations(path=W+'src/b_uris.cpp'):
    s=open(path).read(); s=s[s.index('const vec3 K[][2] = {'):]; s=s[:s.index('};')+1]; v=[float(a) for a in re.findall(r'(-?\d*\.\d+)f',s)]; return np.array(v).reshape(-1,2,3)
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def beam(K,h=.62,sub=6):
    n=len(K); g=lambda i,c: K[min(max(i,0),n-1)][c]
    def cr(k,t,c):
        a,b,d,e=g(k-1,c),g(k,c),g(k+1,c),g(k+2,c)
        if k==0: a=2*b-d
        if k==n-2: e=2*d-b
        return (b*2+(d-a)*t+(a*2-b*5+d*4-e)*t*t+(b*3-a-d*3+e)*t**3)*.5
    Q=[]
    for i in range((n-1)*sub+1):
        k=min(i//sub,n-2); t=i/sub-k; c=cr(k,t,0); d=cr(k,min(1,t+.05),0)-cr(k,max(0,t-.05),0); d/=np.linalg.norm(d); v=cr(k,t,1); v=v-d*(v@d); v/=np.linalg.norm(v); u=np.cross(d,v); Q.append([c+u*a*h+v*b*h for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))])
    return np.array(Q)
def project(P,cam):
    f=180/math.tan(math.radians(cam[5])/2); q=(P-np.array(cam[:3]))@basis(cam[3],cam[4],cam[6]).T; return q[...,:2]/q[...,2:]*f+[320,180]
def mask(K,cam,h=.62,ss=1):
    Q=project(beam(K,h),cam)*ss; m=np.zeros((360*ss,640*ss),np.uint8)
    for i in range(len(Q)-1): cv2.fillConvexPoly(m,cv2.convexHull(np.round(np.r_[Q[i],Q[i+1]]*16).astype(np.int32)),1,shift=4)
    return m
F=180/math.tan(math.radians(55.5/2))
def undistort(im,k1=-.08,k2=.01):
    y,x=np.mgrid[0:360,0:640].astype(np.float32); p=np.stack([(x-319.5)/F,(y-179.5)/F],-1); r2=(p**2).sum(-1,keepdims=True); q=p*(1+k1*r2+k2*r2*r2)*F; return cv2.remap(im,(q[...,0]+319.5).astype(np.float32),(q[...,1]+179.5).astype(np.float32),cv2.INTER_CUBIC)
def film(s):
    import glob,os; n=int((s+1)*29.97); f='fc/n%06d.png'%n
    if os.path.exists(f): return undistort(cv2.imread(f))
    c=cv2.VideoCapture('/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES,n); return undistort(c.read()[1])
P=json.load(open(W+'poses_mine.json')); SEC=(370,372,374,378,380,382)
if __name__=='__main__':
    K=stations(); print(K.shape); T=[]
    for s in SEC:
        if mask(K,P[str(s)]).sum()<50: print('unseen',s); continue
        im=film(s); m=mask(K,P[str(s)]); o=im.copy(); c,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(o,c,-1,(60,60,255),1); cv2.putText(o,str(s),(5,24),0,.8,(0,255,255),2); ys,xs=np.nonzero(m); y0,y1,x0,x1=max(ys.min()-25,0),min(ys.max()+25,360),max(xs.min()-30,0),min(xs.max()+30,640); r=np.hstack([im[y0:y1,x0:x1],o[y0:y1,x0:x1]]) if len(ys) else np.hstack([im,o]); k=1200/r.shape[1]; T.append(cv2.resize(r,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC))
    a=np.vstack(T[:3]); b=np.vstack(T[3:]); h=max(len(a),len(b)); a,b=(cv2.copyMakeBorder(q,0,h-len(q),0,0,cv2.BORDER_CONSTANT) for q in (a,b)); cv2.imwrite('cu.jpg',np.hstack([a,b]))
