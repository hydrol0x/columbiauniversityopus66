# cmp.py OUT SEC [x0 y0 x1 y1 k]  crop in 640x360 px: [frame | frame+outlines | flat model]
import sys,json,subprocess,numpy as np,cv2,os
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2/tools')
import math
P='/tmp/claude-0/s/948675706019/scratchpad/pulitzer/'; WT='/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2/'
K1,K2=-.08,.01; S=2
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def frame(sec,fov):
    im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(sec)//2+1:04d}.jpg'); f=180/math.tan(math.radians(fov)/2); W,H=640*S,360*S; x,y=np.meshgrid((np.arange(W)+.5)/S-320,(np.arange(H)+.5)/S-180); x/=f; y/=f; r=x*x+y*y; g=1+K1*r+K2*r*r; return cv2.remap(im,(x*g*f+320-.5).astype(np.float32),(y*g*f+180-.5).astype(np.float32),cv2.INTER_CUBIC)
COL={0:(.36,.17,.11),4:(.66,.62,.55),5:(.62,.60,.57),11:(.36,.55,.47),8:(0,0,0)}
def render(sec,cam=None):
    c=cam or json.load(open(WT+'poses_mine.json'))[str(sec)]; R=basis(c[3],c[4],c[6]); W,H=640*S,360*S; f=H/2/math.tan(math.radians(c[5])/2)
    raw=f'{P}dump/r{os.getpid()}.raw'; subprocess.run([P+'dump/rast',P+'dump/o.bin',raw,str(W),str(H),str(f)]+[str(v) for v in c[:3]]+[str(v) for v in R.ravel()],check=True); a=np.fromfile(raw,np.float32).reshape(H,W,9); os.remove(raw); return a,c
def shade(a):
    names=open(WT+'src/world.h').read(); import re; n=re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',names,re.S).group(1)); 
    base={'M_BRICK_HALL':(.40,.20,.13),'M_LIMESTONE':(.68,.64,.56),'M_GRANITE':(.66,.64,.61),'M_COPPER':(.42,.60,.52),'M_COPPERDARK':(.20,.19,.16),'M_SASH':(1,1,1),'M_GLASS':(.10,.12,.14),'M_CURTAINWALL':(.13,.19,.25),'M_SIGN':(1,1,1),'M_IRON':(.25,.25,.25),'M_WOOD':(.5,.35,.25),'M_BRONZE':(.45,.35,.2)}
    m=a[...,4].astype(int); alb=np.full(m.shape+(3,),.5,np.float32); seen=[]; i=0; skip={'M_LAYERS'}
    order=[]; 
    for q in n:
        if q in order or q=='M_COUNT': continue
        if q=='M_LAYERS': continue
        order.append(q)
    for k,q in enumerate(order): alb[m==k]=base.get(q,(.5,.5,.5))
    alb*=a[...,5:8]/255 if a[...,5:8].max()>2 else a[...,5:8]
    N=a[...,1:4]; sun=np.array([-.35,-.6,.72]); sh=.45+.35*N[...,2]+.45*np.maximum(0,(N*sun).sum(-1)); img=alb*np.clip(sh,.15,1.4)[...,None]; img[a[...,0]>1e8]=(.8,.85,.92); img[(a[...,8]>=999)&(a[...,0]<1e8)]=(1,0,1); return (np.clip(img,0,1)**(1/1.6)*255)[...,::-1].astype(np.uint8)
def edges(a):
    z=np.where(a[...,0]>1e8,5000,a[...,0]); lz=np.log(z); H,W=z.shape; e=np.zeros((H,W),bool)
    for ax in (0,1):
        t=tuple(slice(0,-1) if q==ax else slice(None) for q in (0,1)); d=np.abs(np.diff(lz,axis=ax)); dn=np.abs(np.diff(a[...,1:4],axis=ax)).sum(-1); dm=np.diff(a[...,4],axis=ax)!=0; e[t]|=(d>.02)|(dn>.6)|dm
    return e
if __name__=='__main__':
    o,sec=sys.argv[1],sys.argv[2]; a,c=render(sec); u=frame(sec,c[5]); e=edges(a); ov=u.copy(); ov[e]=(ov[e]*.3+np.array([80,40,255])*.7).astype(np.uint8); sh=shade(a); T=[u,ov,sh]
    if len(sys.argv)>3: x0,y0,x1,y1=[int(v)*S for v in sys.argv[3:7]]; k=float(sys.argv[7]) if len(sys.argv)>7 else 1; T=[cv2.resize(t[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC) for t in T]
    cv2.imwrite(o,np.hstack(T) if T[0].shape[1]*3<2600 else np.vstack(T),[1,90])
