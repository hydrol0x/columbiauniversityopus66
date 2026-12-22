"""small stand-in for the renderer: the real gbuffer shader and the real textures on a few flights of steps and walls, lit by a plain overcast sky. gl.py WHAT OUT ..."""
import sys,re,math,json,cv2,numpy as np,moderngl
import os; W=os.environ.get('GLW','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f7f89f7e59fa8ec').rstrip('/')+'/'; OLD='GLW' in os.environ; S='/tmp/claude-0/s/948675706019/scratchpad/'
cv2.setNumThreads(2)
names=[x.strip().split('=')[0].strip() for x in re.sub(r'//.*','',re.search(r'enum Mat[^{]*\{(.*?)\};',open(W+'src/world.h').read(),re.S).group(1)).replace('\n',' ').split(',')]; names=[n for n in names if n]; ID={}; k=0
for n in names:
    if n=='M_LAYERS': ID[n]=k; continue
    if n=='M_IRON': k=ID['M_LAYERS']
    ID[n]=k; k+=1
src=open(W+'src/world.cpp').read(); i=src.index('const MatDef kMat'); body=re.sub(r'//.*','',re.sub(r'/\*.*?\*/','',src[i:src.index('\n};',i)])); rows=re.findall(r'\{(Mat\(L_HEDGE\)|M_\w+),([^{}]*)\}',body); num=lambda t:float(t.strip().rstrip('f'))
KD=[num(t) for t in re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\}',src).group(1).split(',')]; ID['Mat(L_HEDGE)']=26; assert len(rows)==ID['M_COUNT'],(len(rows),ID['M_COUNT'])
LAY=[4,5,6,21,23]; mat=np.zeros((len(rows),3,4),'f4')
for r,(l,v) in enumerate(rows):
    v=[num(t) for t in v.split(',')]; L=ID[l]; mat[r]=[[v[4],v[5],v[6],LAY.index(L) if L in LAY else 4],[1/v[0],v[1],v[2],v[3]],[v[7],KD[L],0,0]]
def source(f): return ''.join(source(l.split('"')[1]) if l.startswith('#include "') else l+'\n' for l in open(W+'shaders/'+f).read().split('\n'))
ids='const int '+','.join(f'{a}={ID[b]}' for a,b in re.findall(r'(\w+)=%d',open(W+'src/render.cpp').read()) and zip(re.findall(r'(\w+)=%d',re.search(r'"const int (.*?);',open(W+'src/render.cpp').read()).group(1)),[t.strip() for t in re.search(r'"const int .*?;\\n", (.*?)\);',open(W+'src/render.cpp').read()).group(1).split(',')]))+';\n'
fix=lambda s:s.replace(', 23.)',f', {LAY.index(23)}.)').replace(', 23.))',f', {LAY.index(23)}.))').replace('m0.w == 21.',f'm0.w == {LAY.index(21)}.')
ctx=moderngl.create_context(standalone=True,backend='egl',require=410); H='#version 410 core\n#define WEB 0\n'
prog=ctx.program(vertex_shader=H+ids+source('frame.glsl')+source('gbuffer.vert'),fragment_shader=H+ids+source('frame.glsl')+fix(source('gbuffer.frag')))
def arr(kind,size):
    import glob; o=[]
    for l in LAY:
        c=glob.glob(W+f'assets/textures/{l:02d}_*_{"c" if kind==0 else "n"}.jpg')[0]; a=cv2.imread(c)[...,::-1]
        if kind==0: h=cv2.imread(c[:-5]+'h.jpg',0); a=np.dstack([a,h])
        else: a=np.dstack([a[...,2],a[...,1],a[...,2],a[...,0]])
        if a.shape[0]!=size: a=cv2.resize(a,(size,size),interpolation=cv2.INTER_AREA)
        o.append(np.ascontiguousarray(a))
    if kind==0:   # linear 16-bit so that filtering is right
        q=np.arange(256)/255.; q=np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4).astype('f2'); b=np.empty((len(LAY),size,size,4),'f2')
        for k,a in enumerate(o): b[k,...,:3]=q[a[...,:3]]; b[k,...,3]=a[...,3]/255.
        t=ctx.texture_array((size,size,len(LAY)),4,b.tobytes(),dtype='f2')
    else: t=ctx.texture_array((size,size,len(LAY)),4,np.stack(o).tobytes())
    t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=8; t.repeat_x=t.repeat_y=True; return t
class Mesh:
    def __init__(s): s.v=[]; s.tint=(255,255,255)
    def quad(s,a,b,c,d,m,uv=None,ex=(128,0,255,0)):
        P=np.array([a,b,c,d],float); n=np.cross(P[2]-P[0],P[3]-P[1]); n/=np.linalg.norm(n)
        if uv is None:
            if abs(n[2])>.72: uv=P[:,:2]
            else: t=np.array([-n[1],n[0]]); t/=np.linalg.norm(t); uv=np.stack([P[:,:2]@t,P[:,2]],1)
            if m in('M_GRANITE','M_PINKGRANITE') and not ex[3] and not OLD:
                e=P[1]-P[0]; f=P[2]-P[1]; L,l=(e,f) if np.linalg.norm(e)>np.linalg.norm(f) else (f,e)
                if abs(n[2])>.72:
                    if np.linalg.norm(L)>2.2*np.linalg.norm(l): ex=(128,1+int(((math.atan2(L[1],L[0])+math.pi*2.25)%math.pi)/math.pi*253+.5),255,0)
                elif np.linalg.norm(e[:2])>1.6 and np.ptp(P[:,2])<1.35: ex=(128,128,255,0)
        for k in (0,1,2,0,2,3): s.v.append([*P[k],*n,0,*uv[k],*[t/255 for t in s.tint],ID[m]/255,*[q/255 for q in ex]])
    def stairs(s,x0,y0,x1,y1,z0,z1,m='M_STEP',rise=.152):
        if OLD: m={'M_STEP':'M_JURA','M_STEPPINK':'M_PINKGRANITE'}[m]
        L=y1-y0; n=max(1,int((z1-z0)/rise+.5)); r=(z1-z0)/n; run=L/n; ch=.012; seed=int(abs(x0*7.3+y0*13.7))
        for k in range(n):
            z=z1-(n-1-k)*r; y=y0+k*run; ye=y1 if k==n-1 else y+run+.02; ex=((seed+k)%251,int(min(255,run*255)),255,0)
            f=lambda y0_,z0_,y1_,z1_,v0,v1: s.quad((x0,y0_,z0_),(x1,y0_,z0_),(x1,y1_,z1_),(x0,y1_,z1_),m,None if OLD else np.array([[x0,v0],[x1,v0],[x1,v1],[x0,v1]]),(128,0,255,0) if OLD else ex)
            f(y,z-r-.03,y,z-ch,-r-.03,-ch); f(y,z-ch,y+ch,z,-ch,ch); f(y+ch,z,ye,z,ch,ye-y)
def basis(yaw,pitch,roll=0):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return s,np.cross(s,f),f
T={}
def render(mesh,cam,w=640,h=360,ss=2,tex=2048):
    if tex not in T: T[tex]=(arr(0,tex),arr(1,tex))
    A,Nn=T[tex]; W2,H2=w*ss,h*ss; s,u,f=basis(*cam[3:5],cam[6] if len(cam)>6 else 0); p=np.array(cam[:3]); V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=s,u,-f; V[:3,3]=-V[:3,:3]@p; t=1/math.tan(math.radians(cam[5])/2); n_,F_=.05,2000.; Pm=np.zeros((4,4)); Pm[0,0]=t*h/w; Pm[1,1]=t; Pm[2,2]=-(F_+n_)/(F_-n_); Pm[2,3]=-2*F_*n_/(F_-n_); Pm[3,2]=-1
    VP=(Pm@V).T.astype('f4'); blk=np.zeros(4*4*6+16*4+4*4+9*4+4*4+7*4,'f4'); blk[0:16]=VP.ravel(); blk[64:80]=V.T.astype('f4').ravel(); blk[80:96]=Pm.T.astype('f4').ravel(); o=160; blk[o:o+4]=[*p,0]; blk[o+4:o+8]=[W2,H2,0,0]; blk[o+8:o+12]=[.3,-.6,.74,0]
    ub=ctx.buffer(blk.tobytes()); ub.bind_to_uniform_block(prog['Frame'].binding if 'Frame' in prog else 0); mt=ctx.texture((3,len(mat)),4,mat.tobytes(),dtype='f4'); mt.filter=(moderngl.NEAREST,)*2; gz=ctx.texture((1,1),1,np.array([-100.],'f4').tobytes(),dtype='f4')
    for nm,tx,k in (('uAlb',A,0),('uNrm',Nn,1),('uMat',mt,2),('uGz',gz,3)):
        if nm in prog: tx.use(k); prog[nm].value=k
    if 'uGzR' in prog: prog['uGzR'].value=(1e6,1e6,1,1)
    if 'uLeaf' in prog: prog['uLeaf'].value=1
    if 'uKind' in prog: prog['uKind'].value=0
    d=np.array(mesh.v,'f4'); vb=ctx.buffer(d.tobytes()); va=ctx.vertex_array(prog,[(vb,' '.join(['3f','4f','2f','4f','4f']),*[a if a in prog else None for a in('aP','aN','aUV','aC','aE')])]) if False else None
    fmt=[];nm=[];
    for a,n in (('aP',3),('aN',4),('aUV',2),('aC',4),('aE',4)):
        if a in prog: fmt.append(f'{n}f'); nm.append(a)
        else: fmt.append(f'{n*4}x')
    va=ctx.vertex_array(prog,[(vb,' '.join(fmt),*nm)]); C=[ctx.texture((W2,H2),4,dtype='f4') for _ in range(3)]; fb=ctx.framebuffer(C,ctx.depth_renderbuffer((W2,H2))); fb.use(); fb.clear(0,0,0,0); ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE); va.render()
    g=lambda t:np.frombuffer(t.read(),'f4').reshape(H2,W2,4)[::-1]; o0,o1,o2=g(C[0]),g(C[1]),g(C[2]); e=o1[...,:2]*2-1; n=np.dstack([e,1-abs(e[...,0])-abs(e[...,1])]); t=np.maximum(-n[...,2],0); n[...,0]+=np.where(n[...,0]>=0,-t,t); n[...,1]+=np.where(n[...,1]>=0,-t,t); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    hit=(o0[...,3]>0)|(o0[...,:3].sum(-1)>0); E=(.55+.45*n[...,2])+.22*np.clip(n@np.array([.25,-.75,.6]),0,1); c=o0[...,:3]**2*(E*o0[...,3])[...,None]; c=np.where(hit[...,None],c,.6); c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)
    for x in C+[vb,va,ub,mt,gz,fb]: x.release()
    return c,cv2.resize(hit.astype('f4'),(w,h),interpolation=cv2.INTER_AREA)
srgb=lambda c:np.where(np.clip(c,0,1)<=.0031308,np.clip(c,0,1)*12.92,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055)
show=lambda c,k=1.6:(srgb(c*k)[...,::-1]*255+.5).astype(np.uint8)
def campus():
    m=Mesh(); m.tint=(255,)*3 if OLD else (230,)*3; L=lambda y0,y1,z,x0=-22,x1=21: (setattr(m,'keep',m.tint),setattr(m,'tint',(255,)*3),m.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),'M_JURA'),setattr(m,'tint',m.keep))
    m.stairs(-20.8,-61.7,19.8,-56.82,43.5,45.24); L(-56.82,-54.35,45.24); m.stairs(-20.8,-54.35,19.8,-48.23,45.24,46.52); L(-48.23,-43,46.52); m.stairs(-15.8,-43,15,-32.6,46.52,50.35); L(-32.6,-28,50.35); L(-84.2,-61.7,43.5); m.stairs(-50,-89,49,-84.2,42.0,43.15); m.tint=(255,)*3 if OLD else (255,236,212); m.stairs(-23.2,-123.4,21.4,-120.3,40.9,42.1); m.tint=(255,)*3; L(-120.3,-89,42.05,-50,49); return m
