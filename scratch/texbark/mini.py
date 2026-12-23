"""mini.py SCENE OUT.jpg [key=value ..] : draws one trunk / limb / bed / hedge with the real gbuffer shaders and textures of the worktree, lit by a soft sky. Needs no queue (one object, few seconds)."""
import sys,os,re,math; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S+'texbark/py'); os.environ.setdefault('LP_NUM_THREADS','2')
import numpy as np,cv2,moderngl
R=os.environ.get('REPO','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a12f263c90ebab3c6'); T=os.environ.get('TEXDIR',R+'/assets/textures')
def rd(p): return open(f'{R}/{p}').read()
wh=re.sub(r'//.*','',rd('src/world.h')); en=[x.strip() for x in re.search(r'enum Mat[^{]*\{(.*?)\}',wh,re.S).group(1).split(',') if x.strip()]; names=[]
for t in en:
    n=t.split('=')[0].strip()
    if n in('M_LAYERS','M_COUNT'): continue
    names.append(n)
ID={n:i for i,n in enumerate(names)}
le=re.search(r'enum \{ L_HEDGE = M_LAYERS,(.*?)N_LAYERS',wh).group(1); layers=en[:en.index('M_LAYERS')]+['L_HEDGE']+[x.strip() for x in le.split(',') if x.strip()]; LID={n:i for i,n in enumerate(layers)}
wc=rd('src/world.cpp'); body=re.search(r'kMat\[M_COUNT\] = \{(.*?)\n\};',wc,re.S).group(1); body=re.sub(r'//.*','',body); body=re.sub(r'/\*.*?\*/','',body,flags=re.S); rows=[[x.strip() for x in q.split(',')] for q in re.findall(r'\{([^{}]*)\}',body)]
num=lambda x: float(x.rstrip('f')) if x!='0' else 0.
def lay(x): x=x.replace('Mat(','').replace(')',''); return LID[x]
kM=[[lay(r[0])]+[num(x) for x in r[1:]] for r in rows]; assert len(kM)==len(names),(len(kM),len(names))
depth=[num(x) for x in re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\}',wc).group(1).split(',')]
LN=re.findall(r'"([a-z_]+)"',re.search(r'kLayerName\[N_LAYERS\] = \{(.*?)\}',"".join(rd('src/'+f) for f in os.listdir(R+'/src') if f.endswith('.cpp')),re.S).group(1))
ctx=moderngl.create_standalone_context(backend='egl'); HDR='#version 330 core\n#define WEB 0\n'
ids=open(R+'/src/render.cpp').read(); m=re.search(r'snprintf\(ids, sizeof ids, "(.*?)\\n", (.*?)\);',ids); fmt=m.group(1); al=[x.strip() for x in m.group(2).split(',')]; IDS=fmt%tuple(ID[x] for x in al)+'\n'
fr=rd('shaders/frame.glsl')
def src(f):
    t=rd('shaders/'+f); return re.sub(r'#include "(.*?)"',lambda m:rd('shaders/'+m.group(1)),t)
def prog(d): return ctx.program(vertex_shader='#version 410 core\n#define WEB 0\n'+d+IDS+fr+src('gbuffer.vert'),fragment_shader='#version 410 core\n#define WEB 0\n'+d+IDS+fr+src('gbuffer.frag'))
class Scene: pass
def loadtex(ls,size):
    A=np.zeros((len(ls),size,size,4),np.uint8); Nn=np.zeros_like(A)
    for k,l in enumerate(ls):
        b=f'{T}/{l:02d}_{LN[l]}'; c=cv2.imread(b+'_c.jpg')[...,::-1]; n=cv2.imread(b+'_n.jpg')[...,::-1]; h=cv2.imread(b+'_h.jpg',0); rs=lambda x:x if x.shape[0]==size else cv2.resize(x,(size,size),interpolation=cv2.INTER_AREA); c,n,h=rs(c),rs(n),rs(h); A[k]=np.dstack([c,h]); Nn[k]=np.dstack([n[...,2],n[...,1],n[...,2],n[...,0]])
    lut=np.concatenate([[(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in np.arange(256)/255]]).astype('f2'); Af=np.empty(A.shape,'f2'); Af[...,:3]=lut[A[...,:3]]; Af[...,3]=(A[...,3]/255).astype('f2'); ta=ctx.texture_array((size,size,len(ls)),4,Af.tobytes(),dtype='f2'); tn=ctx.texture_array((size,size,len(ls)),4,Nn.tobytes())
    for t in(ta,tn): t.build_mipmaps(); t.anisotropy=8.; t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
    return ta,tn
def look(p,yaw,pitch): f=np.array([math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch)]); r=np.array([math.sin(yaw),-math.cos(yaw),0]); u=np.cross(r,f); M=np.eye(4); M[0,:3]=r; M[1,:3]=u; M[2,:3]=-f; M[:3,3]=-M[:3,:3]@p; return M
def persp(fov,w,h,n=.05,f=400): t=math.tan(math.radians(fov)/2); P=np.zeros((4,4)); a=w/h; P[0,0]=1/t; P[1,1]=a/t; P[2,2]=(f+n)/(n-f); P[2,3]=2*f*n/(n-f); P[3,2]=-1; return P
def enc(r): return min(255,max(1,int(math.sqrt(max(r,1e-5)/.6)*255+.5)))
def tube(mat,r0,r1,H,bt,plane=False,flare=.36,sides=40,base=np.zeros(3),d=np.array([0,0,1.]),level=0,seg=60,tt=(1,1,1)):
    rep=max(1,int(2*math.pi*r0/1.2+.5)); V=[]; I=[]; u=np.array([1,0,0.]) if abs(d[2])>.5 else np.array([0,0,1.]); u=u-d*(u@d); u/=np.linalg.norm(u); w=np.cross(d,u)
    sw=lambda a,z,r:(r*(1+(flare*max(0,min(1.25,1-z/.9))**3*(1+.3*math.cos(a*5+1.3)+.22*math.cos(a*3-.8)) if level==0 else 0)+(.045*math.sin(a*3+z*.7)+.03*math.sin(a*7-z*1.9) if level==0 else 0)))
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
    for k in range(seg+1):
        z=H*k/seg; p=base+d*z; r=r0+(r1-r0)*k/seg; pz=p[2]; f=ss(.04,.01,r); up=(.74+.36*ss(.5,5.5,pz)) if plane else 1-.14*ss(1.5,5,pz); t=[min(255,b*up*(1-f)+c*f) for b,c in zip(bt,tt)]
        if plane: t[2]*=.9+.1*ss(.5,5,pz)
        for j in range(sides+1):
            a=2*math.pi*(j%sides)/sides; e=u*math.cos(a)+w*math.sin(a); rr=sw(a,pz,r); n=e-d*((sw(a,pz+.06,r)-sw(a,pz-.06,r))/.12)-(w*math.cos(a)-u*math.sin(a))*((sw(a+.12,pz,r)-sw(a-.12,pz,r))/(.24*rr)); n/=np.linalg.norm(n)
            V.append([*(p+e*rr),*n,0,1.2*rep*j/sides,z,t[0]/255,t[1]/255,t[2]/255,mat/255,(77+int(abs(d[0])*90))/255,0,1,enc(r)/255])
    for k in range(seg):
        for j in range(sides): a=k*(sides+1)+j; b=a+1; c=a+sides+1; dd=c+1; I+=[a,b,dd,a,dd,c]
    return np.array(V,'f4'),np.array(I,'i4')
def quad(mat,c,ux,uy,n,tint,uvs=1.,div=1):
    V=[];I=[]
    for s in(-1,1):
        for t in(-1,1): p=np.array(c)+np.array(ux)*t+np.array(uy)*s; uv=(p[0],p[1]) if abs(n[2])>.7 else (p@(np.array(ux)/np.linalg.norm(ux)),p[2]); V.append([*p,*n,0,uv[0]*uvs,uv[1]*uvs,*[x/255 for x in tint],mat/255,1,0,1,0])
    return np.array(V,'f4'),np.array([0,1,3,0,3,2],'i4')
def join(ms):
    V=[];I=[];o=0
    for v,i in ms: V.append(v);I.append(i+o);o+=len(v)
    return np.vstack(V),np.concatenate(I)
def agx(v):
    M=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]]); v=v@M; v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=v*v;x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; l=(v@np.array([.2126,.7152,.0722]))[...,None]; v=np.maximum(v,0)**1.3*1.03; v=l+(v-l)*.97
    I=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]]); return v@I
def tone(c,ev):
    c=c*ev*np.array([.95,1.,1.11]); c=agx(c); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); l=c.max(-1,keepdims=True); k=1+.85*st(.56,.88,l)*(1-l)/np.maximum(l,.1); m=.35*.85*st(.6,.95,l); c=(c*k)*(1-m)+l*k*m; l=np.maximum(c@np.array([.2126,.7152,.0722]),0)[...,None]; q=.42+.49*st(.1,.42,l)+.09*st(.82,.96,l); return np.clip(c*(1+(q-1)*.85),0,1)
def render(tree,stat,cam,W,H,frames=8,tex=2048,sun=None,ev=.9,wet=.34,season=0,ss=1,seed=.3,scale=1.,ret=False):
    W*=ss;H*=ss; mats=set(); 
    for m in(tree,stat):
        if m is not None: mats|=set(np.unique(np.round(m[0][:,12]*255).astype(int)))
    ls=sorted({kM[m][0] for m in mats}); ta,tn=loadtex(ls,tex); M=np.zeros((len(kM),3,4),'f4')
    for k,d in enumerate(kM): M[k]=[[*d[5:8],ls.index(d[0]) if d[0] in ls else 0],[1/d[1],d[2],d[3],d[4]],[d[8],depth[d[0]],0,0]]
    tm=ctx.texture((3,len(kM)),4,M.tobytes(),dtype='f4'); tm.filter=(moderngl.NEAREST,moderngl.NEAREST); gz=ctx.texture((1,1),1,np.zeros(1,'f4').tobytes(),dtype='f4'); leaf=ctx.texture_array((4,4,1),4,bytes(64))
    cols=[ctx.texture((W,H),4,dtype='f4') for _ in range(3)]; fb=ctx.framebuffer(cols,ctx.depth_texture((W,H))); ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE); acc=np.zeros((H,W,3)); st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    P=[]; 
    if tree is not None: P.append((prog('#define INST 1\n'),tree,1))
    if stat is not None: P.append((prog(''),stat,0))
    if os.environ.get('NORMALS'): frames=1
    for f in range(frames):
        h=lambda i,b:(lambda s:s)(sum(((i//b**k)%b)/b**(k+1) for k in range(8))); jx,jy=h(f+1,2)-.5,h(f+1,3)-.5; Pm=persp(cam[5],W,H); Pm[0,2]+=2*jx/W; Pm[1,2]+=2*jy/H; Vw=look(np.array(cam[:3]),math.radians(cam[3]),math.radians(cam[4])); VP=Pm@Vw; I4=np.eye(4)
        su=np.array(sun if sun else [0,0,1.]); su=su/np.linalg.norm(su); ub=np.concatenate([np.concatenate([m.T.ravel() for m in(VP,np.linalg.inv(VP),VP,VP,Vw,Pm,I4,I4,I4,I4)]),np.array([*cam[:3],0,W,H,1/W,1/H,*su,.01,1,1,1,1. if sun else 0]),np.zeros(36),np.zeros(16),np.zeros(8),np.array([f,wet*0,0,0,season,0,0,1]),np.zeros(12)]).astype('f4'); u=ctx.buffer(ub.tobytes()); u.bind_to_uniform_block(0); fb.use(); fb.clear(0,0,0,0)
        for pr,(V,I),kind in P:
            for n,v in(('uAlb',0),('uNrm',1),('uLeaf',2),('uMat',3),('uGz',4),('uKind',kind)):
                if n in pr: pr[n].value=v
            if 'uGzR' in pr: pr['uGzR'].value=(1e6,1e6,1,1)
            ta.use(0);tn.use(1);leaf.use(2);tm.use(3);gz.use(4)
            if 'Frame' in pr: pr['Frame'].binding=0
            vb=ctx.buffer(V.tobytes()); ib=ctx.buffer(I.tobytes()); at=[a for a in('aP','aN','aUV','aC','aE')]; fm=[]; nm=[]
            for a,k in zip(at,(3,4,2,4,4)):
                if a in pr: fm.append(f'{k}f'); nm.append(a)
                else: fm.append(f'{k*4}x')
            con=[(vb,' '.join(fm),*nm)]
            if kind: ins=ctx.buffer(np.array([0,0,0,0, 0,0,scale,seed, 1,1,1,1, 0,0,0,0],'f4').tobytes()); q=[('iP','4f'),('iS','4f'),('iC','4f'),('iE','4f')]; con.append((ins,' '.join(b if a in pr else '16x' for a,b in q)+' /i',*[a for a,b in q if a in pr]))
            ctx.vertex_array(pr,con,ib).render(instances=1)
        g=[np.frombuffer(c.read(),'f4').reshape(H,W,4)[::-1] for c in cols]; z=np.frombuffer(fb.depth_attachment.read(),'f4').reshape(H,W)[::-1]; hit=z<1; alb=g[0][...,:3]**2; ao=g[0][...,3]; e=g[1][...,:2]*2-1; N=np.dstack([e,1-np.abs(e).sum(-1)]); t=np.maximum(-N[...,2],0)[...,None]; N[...,:2]+=np.where(N[...,:2]>=0,-t,t); N/=np.linalg.norm(N,axis=-1,keepdims=True); rough=g[1][...,2]
        if os.environ.get('NORMALS'): cv2.imwrite(os.environ['NORMALS'],(np.hstack([N*.5+.5,g[0][...,:3]])[...,::-1]*255).astype(np.uint8))
        if ret and f==0: ret0=(alb.copy(),N.copy(),ao.copy(),hit.copy())
        yy,xx=np.mgrid[0:H,0:W]; d=np.dstack([(xx+.5)/W*2-1,1-(yy+.5)/H*2,z*2-1,np.ones_like(z)]); p=d@np.linalg.inv(VP).T; p=p[...,:3]/p[...,3:]; Vd=np.array(cam[:3])-p; Vd/=np.linalg.norm(Vd,axis=-1,keepdims=True)
        side=N@np.array([.55,-.65,0]); E=(.20+.80*(.5+.5*N[...,2]))[...,None]*np.array([1,1,1.])*(1+.18*side)[...,None]; aa=ao[...,None]; mb=np.maximum(aa,((aa*(2.0404*alb-.3324)+(-4.7951*alb+.6417))*aa+(2.7552*alb+.6903))*aa); c=E*alb*mb*1.0
        nv=np.clip((N*Vd).sum(-1),0,1); F=.04+.96*(1-nv)**5*(1-rough)**1.5; Rr=2*(N*Vd).sum(-1,keepdims=True)*N-Vd; c+=(F*np.clip(st(-.15,.35,Rr[...,2]),0,1)*.9*ao*(1-.6*rough))[...,None]*.6
        if sun: nl=np.clip(N@su,0,1)*g[2][...,3]; c+=alb*nl[...,None]*np.array([2.6,2.3,1.9])
        c=np.where(hit[...,None],c,1.3); acc+=c
    im=tone(acc/frames,ev); im=(im*255+.5).astype(np.uint8)[...,::-1]; im=cv2.resize(im,(W//ss,H//ss),interpolation=cv2.INTER_AREA) if ss>1 else im
    return (im,ret0) if ret else im
SC={}
BT=dict(plane=(250,244,228),elm=(188,186,186),oak=(188,186,186),old=(168,166,166),locust=(170,168,168),young=(182,180,180),magnolia=(206,200,192),cherry=(150,128,120),pear=(170,160,152))
def scene(name,o):
    g=lambda k,d:float(o.get(k,d)); kind=o.get('tree','plane'); mt=ID[{'plane':'M_BARK_PLANE'}.get(kind,'M_BARK_SMOOTH' if kind in('magnolia','cherry','pear') else 'M_BARK_ROUGH')]; dbh=dict(plane=.84,elm=.62,oak=.5,old=.58,locust=.42,young=.27,magnolia=.2,cherry=.28,pear=.3)[kind]; r=g('r',dbh/2)
    if name in('trunk','close','graze'):
        H=g('H',5.); t=tube(mt,r*1.03,r*.86,H,BT[kind],kind=='plane'); ms=[t]
        if name=='trunk': ms.append(tube(mt,r*.45,r*.18,3.2,BT[kind],kind=='plane',base=np.array([0,0,H*.80]),d=np.array([.75,0,.66])/1.0,level=1)); ms.append(tube(mt,r*.30,r*.1,3.2,BT[kind],kind=='plane',base=np.array([0,0,H*.72]),d=np.array([-.85,-.1,.5])/.99,level=1))
        bed=quad(ID[o.get('bed','M_LEAFBED')],(0,0,0),(8,0,0),(0,8,0),(0,0,1),(214,204,200)); cam=dict(trunk=(0,-g('d',6.),g('z',2.),90,g('pitch',3),g('fov',45)),close=(0,-r-g('d',1.2),g('z',1.6),90,0,g('fov',55)),graze=(-r-.55,-.9,g('z',1.6),58,-4,60))[name]; return join(ms),bed,cam
    if name=='bed':
        m=ID[o.get('mat','M_LEAFBED')]; tc=tuple(int(x) for x in o.get('tint','214,204,200').split(',')); return None,quad(m,(0,0,0),(14,0,0),(0,14,0),(0,0,1),tc),(0,-4,g('z',1.6),90,g('pitch',-22),g('fov',60))
    if name=='wall':
        m=ID[o.get('mat','M_HEDGE')]; return None,join([quad(m,(0,0,.5),(6,0,0),(0,0,.5),(0,-1,0),(255,255,255)),quad(ID['M_LEAFBED'],(0,-4,0),(8,0,0),(0,4,0),(0,0,1),(214,204,200)),quad(m,(0,.6,1.),(6,0,0),(0,.6,0),(0,0,1),(255,255,255))]),(0,-g('d',2.),g('z',1.6),90+g('yaw',0),g('pitch',-25),g('fov',60))
if __name__=='__main__':
    o=dict(a.split('=') for a in sys.argv[3:]); sun=[float(x) for x in o['sun'].split(',')] if 'sun' in o else None; F_,TX,EV,SD=int(o.get('frames',5)),int(o.get('tex',2048)),float(o.get('ev',1.5)),float(o.get('seed',.3))
    if sys.argv[1]=='sheet':
        R_=[]
        for nm,w in(('trunk',560),('close',800),('graze',640)):
            q=dict(o)
            if nm=='close': q.pop('d',0)
            t,s,c=scene(nm,q); R_.append(render(t,s,c,w,900,F_,TX,sun,EV,seed=SD))
        cv2.imwrite(sys.argv[2],np.hstack(R_),[1,94])
    else: t,s,c=scene(sys.argv[1],o); W,H=(int(x) for x in o.get('size','700x900').split('x')); cv2.imwrite(sys.argv[2],render(t,s,c,W,H,F_,TX,sun,EV,seed=SD),[1,94])
