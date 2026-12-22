"""Preview of a sky panorama through the engine's tone curve, in the real frames, without the engine."""
import sys,json,zlib,struct,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151/'
sys.path.insert(0,R+'tools'); import video_match as v
K=json.load(open(S+'poses_pool.json'))
def rgb9(u): s=np.ldexp(1.,(u>>27).astype(int)-24); return np.stack([(u&511)*s,(u>>9&511)*s,(u>>18&511)*s],-1).astype(np.float32)
def pak(path):
    b=open(path,'rb').read(); n,st=struct.unpack('<II',b[:8]); d=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(st,-1); d=np.cumsum(d,1,dtype=np.uint8); return d.T.reshape(-1).tobytes()
def oldsky(name,dir=S+'../../../../../../home/user/columbiauniversityopus66/assets/bake/'):
    b=pak('/home/user/columbiauniversityopus66/assets/bake/sky_%s.pak'%name); w,h=struct.unpack('<ii',b[:8]); return rgb9(np.frombuffer(b[8:],'<u4')).reshape(h,w,3)
def lookup(px,d,wrap=True):
    h,w=px.shape[:2]; u=(np.arctan2(d[...,1],d[...,0])/(2*np.pi)+.5)*w-.5; vv=np.sqrt(np.maximum(np.arcsin(np.clip(d[...,2],0,1))/(np.pi/2),0))*h-.5
    vv=np.clip(vv,0,h-1); u=u%w; i=np.floor(u).astype(int); j=np.floor(vv).astype(int); a=(u-i)[...,None]; b=(vv-j)[...,None]; i1=(i+1)%w; i=i%w; j1=np.minimum(j+1,h-1)
    return (px[j,i]*(1-a)+px[j,i1]*a)*(1-b)+(px[j1,i]*(1-a)+px[j1,i1]*a)*b
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
M=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]])
I=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]])
def agx(c,sat=1.2):
    x=c@M; x=np.clip((np.log2(np.maximum(x,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=x*x; x4=x2*x2
    x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232; l=(x@[.2126,.7152,.0722])[...,None]; x=np.maximum(x,0)**1.3*1.03; x=l+(x-l)*sat; return x@I
GR={'overcast':((.95,1.,1.11),.85,.85),'evening':((.95,1.,1.11),.85,.85),'dusk':((1,1,1),.5,.7)}
def post(c,ev,preset='overcast',uv=None,asp=16/9):
    g,ga,toe=GR.get(preset,((1,1,1),.25,.35)); c=c*ev*.27
    if uv is not None: q=(uv-.5)*[asp*.8,1]; c=c*(1-.22*(q**2).sum(-1))[...,None]
    c=agx(c*np.array(g)); l=c.max(-1); k=1+ga*ss(.56,.88,l)*(1-l)/np.maximum(l,.1); t=(.35*ga*ss(.6,.95,l))[...,None]; c=c*k[...,None]*(1-t)+(l*k)[...,None]*t
    l=np.maximum(c@[.2126,.7152,.0722],0); f=.42+.49*ss(.10,.42,l)+.09*ss(.82,.96,l); c=c*(1+(f-1)*toe)[...,None]; return np.clip(c,0,1)*255
H,W=360,640
def dirs(cam,W=W,H=H):
    yy,xx=np.mgrid[0:H,0:W]; f=H/2/np.tan(np.radians(cam[5])/2); d=np.stack([(xx+.5-W/2)/f,(yy+.5-H/2)/f,np.ones((H,W))],-1)@v.basis(cam[3],cam[4],cam[6]); d/=np.linalg.norm(d,axis=-1,keepdims=True); uv=np.stack([(xx+.5)/W,1-(yy+.5)/H],-1); return d,uv
TINT=np.array([.20,.345,.56]); E=np.array([.5,.88,1])
def shtint(d):  # the present shader's tint of the seen sky
    t=ss(.03,.45,d[...,2])[...,None]; return np.array([.97,1.01,1.04])*(1-t)+np.array([.76,.96,1.13])*t
def day(s):
    l=v.light(s); return 0. if l=='overcast' else float(l.split(':')[1])
def oldview(px,s,d):
    t=day(s); return lookup(px,d)*(TINT**t)*(E**t)*shtint(d)
def expo(px,s,cam):  # exposure of the engine's picture of this second, from its own sky pixels
    im=cv2.imread(S+f'full/{int(s):04d}.png')[:,640:,::-1].astype(float); z=np.load(S+f'full/{int(s):04d}.npz')['z']; m=cv2.erode((z==0).astype(np.uint8),np.ones((5,5)))>0
    d,uv=dirs(cam); c=oldview(px,s,d)[m]; t=im[m]; best=None
    for e in np.arange(-6,6,.05):
        p=post(c[::37],2**e,'overcast',uv[m][::37]); r=np.abs(p-t[::37]).mean()
        if best is None or r<best[0]: best=(r,e)
    return best
if __name__=='__main__':
    px=oldsky('overcast'); print(px.shape,px.mean((0,1)))
    for s in map(int,sys.argv[1:]): print(s,day(s),expo(px,s,K[str(s)]))
    for col in [(1,1,1),(.7,.95,1.2),(.5,.8,1.2),(.4,.7,1.1),(.3,.6,1.)]:
        print(col,[post(np.array(col)[None],2.**e)[0].round().astype(int).tolist() for e in (0,1,2,3,4)])
def sky2(path):
    b=open(path,'rb').read(); m,rl,zl=struct.unpack('<III',b[:12]); t=np.frombuffer(zlib.decompress(b[12:12+zl]),np.uint8); W_,H_,bw,bh=struct.unpack('<4i',t[:16].tobytes()); f=struct.unpack('<7f',t[16:44].tobytes()); n=bw*bh*3; u=t[152:].astype(np.uint16); q=(u[:n]*256+u[n:2*n]).reshape(3,-1); q=np.cumsum(q,1,dtype=np.uint16).T.reshape(bh,bw,3)
    im=cv2.imdecode(np.frombuffer(b[12+zl:],np.uint8),cv2.IMREAD_COLOR)[:,:,::-1].astype(np.float32); base=f[3]+(f[4]-f[3])*q.astype(np.float32)/65535
    uu=((np.arange(W_)+.5)*bw/W_-.5); vv=np.clip((np.arange(H_)+.5)*bh/H_-.5,0,bh-1.001); i=np.floor(uu).astype(int); a=(uu-i)[None,:,None]; j=vv.astype(int); bb=(vv-j)[:,None,None]; g=lambda r,c: base[np.minimum(r,bh-1)][:,c%bw]
    B=(g(j,i)*(1-a)+g(j,i+1)*a)*(1-bb)+(g(j+1,i)*(1-a)+g(j+1,i+1)*a)*bb
    return 2**(B+f[5]+(f[6]-f[5])*im/255),np.array(f[:3])
