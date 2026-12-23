import sys,os,json,cv2,numpy as np
if len(sys.argv)>1 and "." in sys.argv[1]: sys.argv[1]=os.path.abspath(sys.argv[1])
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); os.chdir('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a9e4e60d525aee707')
import film; v=film.v; D='/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/'
OVR=json.load(open(D+'cams.json')) if os.path.exists(D+'cams.json') else {}
def cam(q): f,s=film.view(q); return OVR.get(f'{f}:{s}') or film.cam(f,s)
_c={}
def img(q):
    f,s=film.view(q); p='/tmp/claude-0/s/948675706019/scratchpad/uris4k_raw/'+f'raw_{f}_{s}.png'
    if q not in _c:
        i=cv2.imread(p) if os.path.exists(p) else None
        if i is None: i=film.film(f,s); cv2.imwrite(p,i,[16,1])
        _c[q]=i
    film.size(3840,2160); return _c[q]
def proj(P,c): film.size(3840,2160); return v.project(np.asarray(P,float).reshape(-1,3),c)
def ray(q,u,w,c=None):
    c=c or cam(q); film.size(3840,2160); d=np.array([(u-1920)/v.focal(c[5]),(w-1080)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d/np.linalg.norm(d)
def ortho(q,ax,val,a0,a1,b0,b1,ppm,flip=False,c=None,grid=1):
    """ax: 'y' plane y=val, a=x, b=z ; 'x' plane x=val, a=y, b=z ; 'z' a=x b=y"""
    c=c or cam(q); W=int((a1-a0)*ppm); H=int((b1-b0)*ppm); A,B=np.meshgrid(a0+(np.arange(W)+.5)/ppm,b1-(np.arange(H)+.5)/ppm); V=np.full_like(A,val)
    P={'y':(A,V,B),'x':(V,A,B),'z':(A,B,V)}[ax]; X=np.stack(P,-1).reshape(-1,3); i=img(q); uv,z=proj(X,c); m=(uv.reshape(H,W,2)-.5).astype(np.float32); m[z.reshape(H,W)<.1]=-9
    o=cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC,borderValue=(60,60,60))
    if grid:
        for a in np.arange(np.ceil(a0/grid)*grid,a1,grid): x=int((a-a0)*ppm); cv2.line(o,(x,0),(x,H),(0,255,255) if abs(a/5-round(a/5))<1e-6 else (0,160,160),1); 
        for b in np.arange(np.ceil(b0/grid)*grid,b1,grid): y=int((b1-b)*ppm); cv2.line(o,(0,y),(W,y),(0,255,255) if abs(b/5-round(b/5))<1e-6 else (0,160,160),1)
        for a in np.arange(np.ceil(a0/5)*5,a1,5): cv2.putText(o,f'{a:g}',(int((a-a0)*ppm)+2,12),0,.45,(0,0,255),1)
        for b in np.arange(np.ceil(b0/5)*5,b1,5): cv2.putText(o,f'{b:g}',(2,int((b1-b)*ppm)-2),0,.45,(0,0,255),1)
    if flip: o=o[:,::-1]
    return o
if __name__=='__main__':
    o,ax,val,a0,a1,b0,b1,ppm=sys.argv[1:9]; g=float(os.environ.get('G','1')); r=[]
    for q in sys.argv[9:]:
        i=ortho(q,ax,float(val),float(a0),float(a1),float(b0),float(b1),float(ppm),grid=g); i=i.copy(); cv2.putText(i,q,(40,30),0,.7,(0,0,0),4); cv2.putText(i,q,(40,30),0,.7,(80,255,80),2); r.append(i)
    cv2.imwrite(o,np.vstack(r),[1,93])
