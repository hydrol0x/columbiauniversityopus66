"""mini.py OUT.jpg W H "cam x y z yaw pitch fov" item item ..   key=value options
item: m:NAME[:x,y,z,yaw[,scale]]  (model)   q:MAT:x,y,z:ux,uy,uz:vx,vy,vz:r,g,b   (quad, centre and half axes, normal = u x v)
draws with the real gbuffer shaders, lit by an overcast sky with a dark ring of buildings (diffuse + the specular of light.frag)."""
import sys,os,re,math,struct,zlib; S='/tmp/claude-0/s/948675706019/scratchpad/'; os.environ.setdefault('LP_NUM_THREADS','2')
import numpy as np,cv2,moderngl
R=os.environ.get('REPO',os.getcwd()); T=os.environ.get('TEXDIR',R+'/assets/textures')
def rd(p): return open(f'{R}/{p}').read()
wh=re.sub(r'//.*','',rd('src/world.h')); en=[x.strip() for x in re.search(r'enum Mat[^{]*\{(.*?)\}',wh,re.S).group(1).split(',') if x.strip()]; names=[t.split('=')[0].strip() for t in en if t.split('=')[0].strip() not in('M_LAYERS','M_COUNT')]; ID={n:i for i,n in enumerate(names)}
le=re.search(r'enum \{ L_HEDGE = M_LAYERS,(.*?)N_LAYERS',wh).group(1); layers=en[:en.index('M_LAYERS')]+['L_HEDGE']+[x.strip() for x in le.split(',') if x.strip()]; LID={n:i for i,n in enumerate(layers)}
wc=rd('src/world.cpp'); body=re.search(r'kMat\[M_COUNT\] = \{(.*?)\n\};',wc,re.S).group(1); body=re.sub(r'//.*','',body); body=re.sub(r'/\*.*?\*/','',body,flags=re.S); rows=[[x.strip() for x in q.split(',')] for q in re.findall(r'\{([^{}]*)\}',body)]
num=lambda x: float(x.rstrip('f')) if x!='0' else 0.
kM=[[LID[r[0].replace('Mat(','').replace(')','')]]+[num(x) for x in r[1:]] for r in rows]; assert len(kM)==len(names),(len(kM),len(names))
depth=[num(x) for x in re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\}',wc).group(1).split(',')]; LN=re.findall(r'"([a-z_0-9]+)"',re.search(r'kLayerName\[N_LAYERS\] = \{(.*?)\}',wc,re.S).group(1))
ctx=moderngl.create_standalone_context(backend='egl')
rc=rd('src/render.cpp'); m=re.search(r'snprintf\(ids, sizeof ids, "(.*?)\\n", (.*?)\);',rc); IDS=m.group(1)%tuple(ID[x.strip()] for x in m.group(2).split(','))+'\n'; fr=rd('shaders/frame.glsl')
def src(f): return re.sub(r'#include "(.*?)"',lambda m:src(m.group(1)),rd('shaders/'+f))
def prog(d): return ctx.program(vertex_shader='#version 410 core\n#define WEB 0\n'+d+IDS+fr+src('gbuffer.vert'),fragment_shader='#version 410 core\n#define WEB 0\n'+d+IDS+fr+src('gbuffer.frag'))
def loadtex(ls,size):
    A=np.zeros((len(ls),size,size,4),np.uint8); Nn=np.zeros_like(A)
    for k,l in enumerate(ls):
        b=f'{T}/{l:02d}_{LN[l]}'; c=cv2.imread(b+'_c.jpg')[...,::-1]; n=cv2.imread(b+'_n.jpg')[...,::-1]; h=cv2.imread(b+'_h.jpg',0); rs=lambda x:x if x.shape[0]==size else cv2.resize(x,(size,size),interpolation=cv2.INTER_AREA); c,n,h=rs(c),rs(n),rs(h); A[k]=np.dstack([c,h]); Nn[k]=np.dstack([n[...,2],n[...,1],n[...,2],n[...,0]])
    x=np.arange(256)/255; lut=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype('f2'); Af=np.empty(A.shape,'f2'); Af[...,:3]=lut[A[...,:3]]; Af[...,3]=(A[...,3]/255).astype('f2'); ta=ctx.texture_array((size,size,len(ls)),4,Af.tobytes(),dtype='f2'); tn=ctx.texture_array((size,size,len(ls)),4,Nn.tobytes())
    for t in(ta,tn): t.build_mipmaps(); t.anisotropy=8.; t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
    return ta,tn
def look(p,yaw,pitch): f=np.array([math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch)]); r=np.array([math.sin(yaw),-math.cos(yaw),0]); u=np.cross(r,f); M=np.eye(4); M[0,:3]=r; M[1,:3]=u; M[2,:3]=-f; M[:3,3]=-M[:3,:3]@p; return M
def persp(fov,w,h,n=.05,f=600): t=math.tan(math.radians(fov)/2); P=np.zeros((4,4)); a=w/h; P[0,0]=1/t; P[1,1]=a/t; P[2,2]=(f+n)/(n-f); P[2,3]=2*f*n/(n-f); P[3,2]=-1; return P
def model(n,lod=0):
    r=open(f'{R}/assets/models/{n}.mdl','rb').read(); N,st=struct.unpack('<II',r[:8]); d=np.frombuffer(zlib.decompress(r[8:]),np.uint8); k=len(d)//st; b=(np.cumsum(d[:k*st].reshape(st,k).T.astype(np.int64),0)%256).astype(np.uint8).tobytes()[:N]; nl=struct.unpack('<i',b[:4])[0]; o=32
    for l in range(nl):
        nv,ni=struct.unpack('<ii',b[o:o+8]); o+=8; v=np.frombuffer(b[o:o+nv*32],np.uint8).reshape(nv,32); o+=nv*32; I=np.frombuffer(b[o:o+ni*4],np.uint32); o+=ni*4
        if l==lod: break
    p=v[:,:12].copy().view('f4'); q=v[:,12:16].copy().view('u4')[:,0].astype(np.int64); sx=lambda a:np.where(a>511,a-1024,a)/511.; nn=np.stack([sx(q&1023),sx(q>>10&1023),sx(q>>20&1023)],-1); V=np.zeros((nv,17),'f4'); V[:,:3]=p; V[:,3:6]=nn; V[:,7:9]=v[:,16:24].copy().view('f4'); V[:,9:13]=v[:,24:28]/255.; V[:,13:17]=v[:,28:32]/255.; return V,I.astype('i4')
def quad(mat,c,u,v,tint,ex=(1,0,1,0)):
    c,u,v=[np.array(x,float) for x in(c,u,v)]; n=np.cross(u,v); n/=np.linalg.norm(n); V=[]
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): p=c+u*a+v*b; w=np.array([-n[1],n[0],0]) if abs(n[2])<.72 else np.array([1,0,0]); w=w/np.linalg.norm(w); uv=(p[0],p[1]) if abs(n[2])>.72 else (p@w,p[2]); V.append([*p,*n,0,*uv,*[x/255 for x in tint],ID[mat]/255,*ex])
    return np.array(V,'f4'),np.array([0,1,2,0,2,3],'i4')
def join(ms):
    V=[];I=[];o=0
    for v,i in ms: V.append(v);I.append(i+o);o+=len(v)
    return np.vstack(V),np.concatenate(I)
def agx(v):
    M=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]]); v=v@M; v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=v*v;x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; l=(v@np.array([.2126,.7152,.0722]))[...,None]; v=np.maximum(v,0)**1.3*1.03; v=l+(v-l)*.97
    I=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]]); return v@I
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tone(c,ev):
    c=c*ev*np.array([.95,1.,1.11]); c=agx(c); l=c.max(-1,keepdims=True); k=1+.85*sm(.56,.88,l)*(1-l)/np.maximum(l,.1); m=.35*.85*sm(.6,.95,l); c=(c*k)*(1-m)+l*k*m; l=np.maximum(c@np.array([.2126,.7152,.0722]),0)[...,None]; q=.42+.49*sm(.1,.42,l)+.09*sm(.82,.96,l); return np.clip(c*(1+(q-1)*.85),0,1)
def envL(D,rough):       # radiance of the surroundings along D, horizon blurred by the roughness
    z=D[...,2]; w=.10+.9*rough**1.5; sky=(.62+.38*np.clip(z,0,1))[...,None]*np.array([.97,1.,1.05]); bl=np.array([.17,.155,.145]); gr=np.array([.17,.14,.135]); az=np.arctan2(D[...,1],D[...,0]); hz=.20+.12*np.sin(az*3+1)+.08*np.sin(az*7)       # skyline
    s=sm(-w*.6,w*.6,z-hz)[...,None]; g=sm(-w*.5,w*.5,z)[...,None]; return sky*s+(1-s)*(bl*g+gr*(1-g))
def envE(N): z=N[...,2]; u=(.5+.5*z)[...,None]; return (.92*u**1.35)*np.array([.97,1.,1.04])+(1-u)*np.array([.17,.145,.14])*.8
def render(parts,cam,W,H,frames=4,tex=1024,ev=1.6,ss=1,insts=True,off=(0,0,0)):
    W*=ss;H*=ss; mats=set()
    for k,(V,I),x in parts: mats|=set(np.unique(np.round(V[:,12]*255).astype(int)))
    ls=sorted({kM[m][0] for m in mats}|{LID[x] for x in os.environ.get('LAYERS','M_CONCRETE,M_COPPER').split(',')}|{23}); ta,tn=loadtex(list(range(len(LN))) if os.environ.get('ALL') else ls,tex); M=np.zeros((len(kM),3,4),'f4'); LM={l:i for i,l in enumerate(ls)}
    for k,d in enumerate(kM): M[k]=[[*d[5:8],LM.get(d[0],0)],[1/d[1],d[2],d[3],d[4]],[d[8],depth[d[0]],0,0]]
    tm=ctx.texture((3,len(kM)),4,M.tobytes(),dtype='f4'); tm.filter=(moderngl.NEAREST,moderngl.NEAREST); gz=ctx.texture((1,1),1,np.zeros(1,'f4').tobytes(),dtype='f4'); leaf=ctx.texture_array((4,4,1),4,bytes(64))
    cols=[ctx.texture((W,H),4,dtype='f4') for _ in range(3)]; fb=ctx.framebuffer(cols,ctx.depth_texture((W,H))); ctx.enable(moderngl.DEPTH_TEST); ctx.enable(moderngl.CULL_FACE); acc=np.zeros((H,W,3)); global IDS; fix=lambda t:re.sub(r'const float LAY_(\w+)=(\d+)\.',lambda m:f'const float LAY_{m.group(1)}={LM[int(m.group(2))]}.',re.sub(r'vec3\(([^;]*?), 23\.\)',lambda m:f'vec3({m.group(1)}, {LM[23]}.)',t))
    pr={d:ctx.program(vertex_shader='#version 410 core\n#define WEB 0\n'+d+IDS+fr+src('gbuffer.vert'),fragment_shader='#version 410 core\n#define WEB 0\n'+d+fix(IDS+fr+src('gbuffer.frag'))) for d in{('#define INST 1\n' if k=='m' else '') for k,_,_ in parts}}
    buf=[(k,ctx.buffer(V.tobytes()),ctx.buffer(I.tobytes()),x) for k,(V,I),x in parts]
    for f in range(frames):
        h=lambda i,b:sum(((i//b**k)%b)/b**(k+1) for k in range(8)); jx,jy=h(f+1,2)-.5,h(f+1,3)-.5; Pm=persp(cam[5],W,H); Pm[0,2]+=2*jx/W; Pm[1,2]+=2*jy/H; Vw=look(np.array(cam[:3]),math.radians(cam[3]),math.radians(cam[4])); VP=Pm@Vw; I4=np.eye(4)
        ub=np.concatenate([np.concatenate([m.T.ravel() for m in(VP,np.linalg.inv(VP),VP,VP,Vw,Pm,I4,I4,I4,I4)]),np.array([*cam[:3],0,W,H,1/W,1/H,0,0,1,.01,1,1,1,0]),np.zeros(36),np.zeros(16),np.zeros(8),np.array([f,0,0,0,0,0,0,1]),np.zeros(12)]).astype('f4'); u=ctx.buffer(ub.tobytes()); u.bind_to_uniform_block(0); fb.use(); fb.clear(0,0,0,0)
        for k,vb,ib,x in buf:
            p=pr['#define INST 1\n' if k=='m' else '']
            for n,v in(('uAlb',0),('uNrm',1),('uLeaf',2),('uMat',3),('uGz',4),('uKind',0)):
                if n in p: p[n].value=v
            if 'uGzR' in p: p['uGzR'].value=(1e6,1e6,1,1)
            ta.use(0);tn.use(1);leaf.use(2);tm.use(3);gz.use(4)
            if 'Frame' in p: p['Frame'].binding=0
            fm=[];nm=[]
            for a,c in zip(('aP','aN','aUV','aC','aE'),(3,4,2,4,4)):
                if a in p: fm.append(f'{c}f'); nm.append(a)
                else: fm.append(f'{c*4}x')
            con=[(vb,' '.join(fm),*nm)]
            if k=='m':
                ins=ctx.buffer(np.array([x[0],x[1],x[2],math.radians(x[3]), 0,0,x[4],.37, 1,1,1,1, 0,0,0,0],'f4').tobytes()); q=[('iP','4f'),('iS','4f'),('iC','4f'),('iE','4f')]; con.append((ins,' '.join(b if a in p else '16x' for a,b in q)+' /i',*[a for a,b in q if a in p]))
            ctx.vertex_array(p,con,ib).render(instances=1)
        g=[np.frombuffer(c.read(),'f4').reshape(H,W,4)[::-1] for c in cols]; z=np.frombuffer(fb.depth_attachment.read(),'f4').reshape(H,W)[::-1]; hit=z<1; alb=g[0][...,:3]**2; ao=g[0][...,3]; e=g[1][...,:2]*2-1; N=np.dstack([e,1-np.abs(e).sum(-1)]); t=np.maximum(-N[...,2],0)[...,None]; N[...,:2]+=np.where(N[...,:2]>=0,-t,t); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-6); rough=g[1][...,2]; cls=np.round(g[1][...,3]*3).astype(int)
        yy,xx=np.mgrid[0:H,0:W]; d=np.dstack([(xx+.5)/W*2-1,1-(yy+.5)/H*2,z*2-1,np.ones_like(z)]); P=d@np.linalg.inv(VP).T; P=P[...,:3]/P[...,3:]; Vd=np.array(cam[:3])-P; Vd/=np.linalg.norm(Vd,axis=-1,keepdims=True)
        metal=(cls==1)[...,None]; f0=np.where(metal,alb,.04); nv0=(N*Vd).sum(-1); N=np.where((nv0<.02)[...,None],N+Vd*(.02-nv0)[...,None],N); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-6); aa=ao[...,None]; mb=np.maximum(aa,((aa*(2.0404*alb-.3324)+(-4.7951*alb+.6417))*aa+(2.7552*alb+.6903))*aa); c=envE(N)*alb*mb*(~metal)
        nv=np.clip((N*Vd).sum(-1),0,1); r=rough; rx=1-r; ry=.0425-.0275*r; rz=1.04-.572*r; rw=-.04+.022*r; a4=np.minimum(rx*rx,2**(-9.28*nv))*rx+ry; ax=-1.04*a4+rz; ay=1.04*a4+rw; spec=f0*ax[...,None]+ay[...,None]; Rr=2*(N*Vd).sum(-1,keepdims=True)*N-Vd; k=(r*r*.5)[...,None]; Rr=Rr*(1-k)+N*k; Rr/=np.linalg.norm(Rr,axis=-1,keepdims=True); so=np.clip((nv+ao)**(2.**(-16*r-1))-1+ao,0,1)[...,None]; c=c+envL(Rr,r)*so*spec+g[2][...,:3]
        c=np.where(hit[...,None],c,1.35); acc+=c
    im=tone(acc/frames,ev); im=(im*255+.5).astype(np.uint8)[...,::-1]; return cv2.resize(im,(W//ss,H//ss),interpolation=cv2.INTER_AREA) if ss>1 else im
def main(a):
    out=a[0]; W,H=int(a[1]),int(a[2]); cam=[float(x) for x in a[3].split()]; o={}; parts=[]
    for t in a[4:]:
        if t.startswith('m:'):
            q=t.split(':'); x=[float(v) for v in q[2].split(',')] if len(q)>2 else []; x+=[0,0,0,0,1][len(x):]; parts.append(('m',model(q[1]),x))
        elif t.startswith('q:'):
            q=t.split(':'); f=lambda s:[float(v) for v in s.split(',')]; parts.append(('q',quad(q[1],f(q[2]),f(q[3]),f(q[4]),f(q[5]) if len(q)>5 else (255,255,255)),None))
        else: k,v=t.split('='); o[k]=v
    im=render(parts,cam,W,H,int(o.get('frames',4)),int(o.get('tex',1024)),float(o.get('ev',1.6)),int(o.get('ss',1))); cv2.imwrite(out,im,[1,94]); return im
if __name__=='__main__': main(sys.argv[1:])
