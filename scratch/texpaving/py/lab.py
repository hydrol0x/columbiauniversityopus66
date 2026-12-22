"""lab.py : the engine's own gbuffer.frag on a flat piece of ground under the overcast sky, without the scene (llvmpipe, seconds). Pavements only."""
import moderngl,numpy as np,cv2,re,math,struct,zlib,os,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.environ.get('REPO','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5752e68752e8706b'); cv2.setNumThreads(2)
src=re.sub(r'//.*','',open(R+'/src/world.h').read()); MAT=[]; IDX={}; k=0
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',src,re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if not n: continue
    if '=' in t: k=IDX[t.split('=')[1].strip()]
    IDX[n]=k; k+=1
NL=IDX['M_LAYERS']; IDX['L_HEDGE']=NL; IDX['L_MULCH']=NL+1
wc=open(R+'/src/world.cpp').read(); blk=wc[wc.index('kMat[M_COUNT]'):]; blk=re.sub(r'/\*.*?\*/','',re.sub(r'//[^\n]*','',blk[:blk.index('\n};')])); blk=blk[blk.index('{')+1:]
rows=[[x.strip() for x in r.split(',')] for r in re.findall(r'\{([^{}]*)\}',blk)]; num=lambda x:float(x.rstrip('f')) if not x.startswith(('M_','Mat(')) else float(IDX[x.replace('Mat(','').replace(')','')])
KM=[[num(x) for x in r] for r in rows]; KD=[float(x.strip().rstrip('f')) for x in re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\}',wc).group(1).split(',')]
names=re.search(r'kLayerName\[N_LAYERS\] = \{(.*?)\};',wc,re.S).group(1).replace('"','').replace('\n','').split(','); names=[n.strip() for n in names]
def shader(f,d=0):
    o=[]
    for l in open(R+'/shaders/'+f).read().split('\n'):
        m=re.match(r'#include "(.*)"',l); o.append(shader(m.group(1),d+1) if m else l)
    return '\n'.join(o)
def halve(a): return ((a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4)
class Lab:
    def __init__(s,layers=(7,8,10,23),size=2048,tex=None,gloss=None,alpha=False):
        s.g=g=moderngl.create_context(standalone=True,backend='egl'); s.L=list(layers); s.size=size; s.tex=tex or R+'/assets/textures/'; s.gloss=gloss
        ids='const int '+','.join(f'{a}={IDX[b]}' for a,b in dict(GLASS='M_GLASS',CURTAIN='M_CURTAINWALL',CITYWALL='M_CITYWALL',GLOBE='M_GLOBE',LAMPGLOW='M_LAMPGLOW',HEADLT='M_HEAD',TAILLT='M_TAIL',SIGNM='M_SIGN',CARPAINT='M_CARPAINT',CARGLASS='M_CARGLASS',WATERM='M_WATER',LAWN='M_LAWN',IVY='M_IVY',LEAFM='M_LEAF',DECKBRICK='M_DECKBRICK',SETT='M_SETT',TANPAVER='M_TANPAVER',LITROOM='M_LITROOM',HERRING='M_HERRINGBONE',HEXP='M_HEX',PAVERM='M_PAVER',ASPH='M_ASPHALT',WALKM='M_SIDEWALK',BURLAP='M_BURLAP',GRANITEM='M_GRANITE',PINKGRAN='M_PINKGRANITE',STEPM='M_STEP',STEPPINK='M_STEPPINK',RUBBERM='M_RUBBER').items())+';\n'
        fr=shader('gbuffer.frag'); fr=fr.replace(', 23.))',f', {float(s.L.index(23))}))') if 23 in s.L else fr
        H='#version 410 core\n#define WEB 0\n'
        vs=H+'layout(location=0) in vec4 aP; uniform mat4 uM; out vec3 vP; out vec3 vN; out vec2 vUV; out vec4 vC; flat out int vMat; out vec4 vE; out vec3 vL; flat out vec4 vI; flat out vec4 vIC; out vec3 vLN; flat out vec2 vYaw; void main(){ vP=aP.xyz; vN=vec3(0,0,1); vUV=aP.xy; vC=vec4(1); vMat=int(aP.w+.5); vE=vec4(1,0,1,0); vL=vP; vI=vec4(0); vIC=vec4(1); vLN=vN; vYaw=vec2(1,0); gl_Position=uM*vec4(aP.xyz,1.); }'
        s.pg=g.program(vertex_shader=vs,fragment_shader=H+ids+shader('frame.glsl')+fr); s.ubo=g.buffer(reserve=6*64+4*64+4*16+9*16+4*16+7*16); s.ubo.bind_to_uniform_block(0); s.pg['Frame'].binding=0
        s.load(); m=np.zeros((len(KM),3,4),'f4')
        for i,r in enumerate(KM):
            l=int(r[0]); m[i]=[[r[5],r[6],r[7],s.L.index(l) if l in s.L else 0],[1/r[1],r[2],r[3],r[4]],[r[8],KD[l] if l<len(KD) else 0,0,0]]
        s.m=m; s.tm=g.texture((3,len(KM)),4,m.tobytes(),dtype='f4'); s.tm.filter=(moderngl.NEAREST,)*2
        pp=re.search(r'vec3 agx\(vec3 v\) \{.*?\n\}',shader('post.frag'),re.S).group(0)
        s.pl=g.program(vertex_shader=H+'out vec2 vUV; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); vUV=p; gl_Position=vec4(p*2.-1.,0,1);}',fragment_shader=H+shader('frame.glsl')+'''in vec2 vUV; layout(location=0) out vec4 o; uniform sampler2D uG0,uG1,uD,uSky; 
void main(){ float d=texelFetch(uD,ivec2(gl_FragCoord.xy),0).r; vec3 P=worldPos(vUV,d); vec3 V=uCam.xyz-P; float dist=length(V); V/=dist; if(d>=1.){ o=vec4(textureLod(uSky,skyUV(-V),0.).rgb,1); return; }
 vec4 g0=texelFetch(uG0,ivec2(gl_FragCoord.xy),0),g1=texelFetch(uG1,ivec2(gl_FragCoord.xy),0); vec3 alb=g0.rgb*g0.rgb,N=octDec(g1.xy); float rough=g1.z,ao=g0.a; if(dot(N,V)<.02) N=normalize(N+V*(.02-dot(N,V)));
 vec3 E=max(vec3(0),uSkySH[0].rgb+uSkySH[1].rgb*N.y+uSkySH[2].rgb*N.z+uSkySH[3].rgb*N.x+uSkySH[4].rgb*(N.x*N.y)+uSkySH[5].rgb*(N.y*N.z)+uSkySH[6].rgb*(3.*N.z*N.z-1.)+uSkySH[7].rgb*(N.x*N.z)+uSkySH[8].rgb*(N.x*N.x-N.y*N.y));
 vec3 mb=max(vec3(ao),((ao*(2.0404*alb-.3324)+(-4.7951*alb+.6417))*ao+(2.7552*alb+.6903))*ao); vec3 col=E*alb*mb; float nv=sat(dot(N,V)); vec4 r=rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a004=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 ab=vec2(-1.04,1.04)*a004+r.zw; vec3 spec=vec3(.04)*ab.x+ab.y;
 vec3 Q=reflect(-V,N); Q=normalize(mix(Q,N,rough*rough*.5)); vec3 env=textureLod(uSky,skyUV(vec3(Q.xy,abs(Q.z))),1.+rough*6.5).rgb; float so=sat(pow(nv+ao,exp2(-16.*rough-1.))-1.+ao); col+=env*spec*so; o=vec4(col,1.); }''')
        s.sky(); s.gp=g.program(vertex_shader=H+'out vec2 vUV; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); vUV=p; gl_Position=vec4(p*2.-1.,0,1);}',fragment_shader=H+'uniform vec4 uPost; uniform sampler2D uT; uniform float ev; uniform vec4 uGrade; uniform float uToe; float sat(float x){return clamp(x,0.,1.);} in vec2 vUV; out vec4 o;'+pp+'''void main(){ vec3 c=texelFetch(uT,ivec2(gl_FragCoord.xy),0).rgb*ev; c*=uGrade.rgb; c=agx(c); { float l = max(c.r, max(c.g, c.b)); float k = 1. + uGrade.a * smoothstep(.56, .88, l) * (1. - l) / max(l, .1); c = mix(c * k, vec3(l * k), .35 * uGrade.a * smoothstep(.60, .95, l)); } { float l = max(dot(c, vec3(.2126, .7152, .0722)), 0.); c *= mix(1., .42 + .49 * smoothstep(.10, .42, l) + .09 * smoothstep(.82, .96, l), uToe); } o=vec4(clamp(c,0.,1.),1); }''')
        s.vaoE=g.vertex_array(s.pl,[]); s.vaoP=g.vertex_array(s.gp,[]); s.fb=None; s.edge=None
    def load(s):
        g=s.g; n=len(s.L); z=s.size; s.ta=g.texture_array((z,z,n),4); s.tn=g.texture_array((z,z,n),4); s.ta.build_mipmaps(); s.tn.build_mipmaps()
        import ctypes; from ctypes import util; gl=ctypes.CDLL('libGL.so.1') if util.find_library('GL') else ctypes.CDLL('libGLESv2.so.2'); s.gl=gl; f=gl.glTexImage3D; f.argtypes=[ctypes.c_uint,ctypes.c_int,ctypes.c_int]+[ctypes.c_int]*4+[ctypes.c_uint,ctypes.c_uint,ctypes.c_void_p]; f.restype=None; s.ta.use(0)
        for k in range(int(math.log2(z))+1): f(0x8C1A,k,0x8C43,z>>k,z>>k,n,0,0x1908,0x1401,None)
        for i,l in enumerate(s.L): s.put(i,l)
        for t in (s.ta,s.tn): t.anisotropy=8.; t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.repeat_x=t.repeat_y=True
    def put(s,i,l):
        z=s.size; p=f'{s.tex}{l:02d}_{names[l]}_'; p=p if os.path.exists(p+'c.jpg') else f'{R}/assets/textures/{l:02d}_{names[l]}_'; c=cv2.imread(p+'c.jpg')[...,::-1]; h=cv2.imread(p+'h.jpg',0) if os.path.exists(p+'h.jpg') else np.full(c.shape[:2],255,np.uint8); a=np.dstack([c,h]).astype(np.float32); q=cv2.imread(p+'n.jpg')[...,::-1].astype(np.float32); b=np.stack([q[...,2],q[...,1],q[...,2],q[...,0]],-1)
        while a.shape[0]>z: a,b=halve(a),halve(b)
        lv=0; rough0=None; slope=None
        if s.gloss and l in s.gloss: x=b[...,3]/127.5-1; y=b[...,1]/127.5-1; slope=x*x+y*y
        while True:
            w=b
            if slope is not None:
                x=b[...,3]/127.5-1; y=b[...,1]/127.5-1; var=np.maximum(slope-x*x-y*y,0); r=b[...,0]/255; w=b.copy(); w[...,0]=w[...,2]=255*np.clip(np.sqrt(np.sqrt(r**4+var)),0,1)
            s.up(s.ta,lv,i,a); s.up(s.tn,lv,i,w)
            if a.shape[0]==1: break
            a,b=halve(a),halve(b); lv+=1
            if slope is not None: slope=halve(slope)
    def up(s,t,lv,i,a):
        import ctypes
        d=np.ascontiguousarray(np.clip(a+.5,0,255).astype(np.uint8)); t.use(0); s.g.finish(); f=s.gl.glTexSubImage3D; f.argtypes=[ctypes.c_uint]+[ctypes.c_int]*7+[ctypes.c_uint,ctypes.c_uint,ctypes.c_void_p]; f.restype=None; z=a.shape[0]; f(0x8C1A,lv,0,0,i,z,z,1,0x1908,0x1401,d.ctypes.data)
    def sky(s,name='overcast'):
        d=open('/home/user/columbiauniversityopus66/assets/bake/sky_'+name+'.pak','rb').read(); n,st=struct.unpack('II',d[:8]); t=np.frombuffer(zlib.decompress(d[8:]),np.uint8); r=np.zeros(n,np.uint8); m=n//st
        for k in range(st): r[k:m*st:st]=np.cumsum(t[k*m:(k+1)*m],dtype=np.uint64).astype(np.uint8)
        w,h=struct.unpack('ii',r[:8].tobytes()); u=np.frombuffer(r[8:].tobytes(),'<u4'); e=np.ldexp(1.,(u>>27).astype(int)-24); px=np.stack([(u&511)*e,(u>>9&511)*e,(u>>18&511)*e],-1).astype('f4').reshape(h,w,3); s.px=px
        s.ts=s.g.texture((w,h),3,px.tobytes(),dtype='f4'); s.ts.build_mipmaps(); s.ts.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
        v=(np.arange(h)+.5)/h; el=v*v*np.pi/2; dv=2*v/h*np.pi/2; a=((np.arange(w)+.5)/w-.5)*2*np.pi; W=(np.cos(el)*dv*2*np.pi/w)[:,None]; dx=np.cos(el)[:,None]*np.cos(a); dy=np.cos(el)[:,None]*np.sin(a); dz=np.sin(el)[:,None]*np.ones_like(a); C=[.282095+0*dx,.488603*dy,.488603*dz,.488603*dx,1.092548*dx*dy,1.092548*dy*dz,.315392*(3*dz*dz-1),1.092548*dx*dz,.546274*(dx*dx-dy*dy)]; A=[1,2/3,2/3,2/3]+[.25]*5; K=[.282095]+[.488603]*3+[1.092548,1.092548,.315392,1.092548,.546274]; s.sh=[(np.minimum(px,400)*(W*c)[...,None]).sum((0,1))*A[k]*K[k] for k,c in enumerate(C)]
    def frame(s,cam,w,h,jx=0,jy=0,fr=0,wet=.34):
        x,y,z,yaw,pitch,fov=cam[:6]; roll=math.radians(cam[6]) if len(cam)>6 else 0.; a,b=math.radians(yaw),math.radians(pitch); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); r=np.array([math.sin(a),-math.cos(a),0]); u=np.cross(r,f); r,u=r*math.cos(roll)+u*math.sin(roll)*s.rs,u*math.cos(roll)-r*math.sin(roll)*s.rs; V=np.eye(4); V[0,:3]=r; V[1,:3]=u; V[2,:3]=-f; V[:3,3]=-V[:3,:3]@np.array([x,y,z]); t=1/math.tan(math.radians(fov)/2); n,F=.05,2000.; P=np.zeros((4,4)); P[0,0]=t*h/w; P[1,1]=t; P[2,2]=-(F+n)/(F-n); P[2,3]=-2*F*n/(F-n); P[3,2]=-1; P[0,2]=jx*2/w; P[1,2]=jy*2/h; VP=P@V; m4=lambda M:M.T.astype('f4').tobytes(); v4=lambda *q:np.array(q,'f4').tobytes()
        d=m4(VP)+m4(np.linalg.inv(VP))+m4(VP)*2+m4(V)+m4(P)+b'\0'*256+v4(x,y,z,0)+v4(w,h,1/w,1/h)+v4(0,0,1,0)+v4(0,0,0,0)+b''.join(v4(*q,0) for q in s.sh)+b'\0'*64+v4(0,.008,20,0)+v4(0,0,0,0)+v4(fr,wet,0,0)+v4(0,1,0,0)+b'\0'*48; s.ubo.write(d); s.pg['uM'].write(m4(VP))
    def shot(s,cam,quads,w=960,h=540,n=6,ev=None,wet=.34,raw=False,tri=()):
        """quads: list of (matname, x0,y0,x1,y1)"""
        g=s.g
        if s.fb is None or s.fb.size!=(w,h): s.t0=[g.texture((w,h),4,dtype='f2') for _ in range(3)]; s.dp=g.depth_texture((w,h)); s.dp.compare_func=''; s.fb=g.framebuffer(s.t0,s.dp); s.lt=g.texture((w,h),4,dtype='f4'); s.fl=g.framebuffer([s.lt]); s.pt=g.texture((w,h),4,dtype='f4'); s.fp=g.framebuffer([s.pt])
        v=[]
        for m,x0,y0,x1,y1 in quads: i=IDX[m]; v+=[(x0,y0,0,i),(x1,y0,0,i),(x1,y1,0,i),(x0,y0,0,i),(x1,y1,0,i),(x0,y1,0,i)]
        for m,T in tri:
            i=IDX[m]; T=np.asarray(T,'f4').reshape(-1,3); v+=np.c_[T,np.full(len(T),i,'f4')].tolist()
        va=g.vertex_array(s.pg,[(g.buffer(np.array(v,'f4').tobytes()),'4f','aP')]); acc=0; J=[((k*.7548776662)%1-.5,(k*.5698402910)%1-.5) for k in range(1,n+1)]
        def setu(p,k,x):
            if k in p: p[k].value=x
        for k in range(n):
            s.frame(cam,w,h,*J[k],fr=k,wet=wet); s.fb.use(); s.fb.clear(0,0,0,0,1.); g.enable(moderngl.DEPTH_TEST); s.ta.use(0); s.tn.use(1); s.tm.use(3)
            for a,b in (('uAlb',0),('uNrm',1),('uLeaf',0),('uMat',3),('uGz',4),('uKind',0),('uLawn',9),('uEdge',5)): setu(s.pg,a,b)
            if s.edge is not None: s.edge.use(5); setu(s.pg,'uEdgeR',s.edgeR)
            va.render(); s.fl.use(); g.disable(moderngl.DEPTH_TEST); s.t0[0].use(0); s.t0[1].use(1); s.dp.use(2); s.ts.use(3)
            for a,b in (('uG0',0),('uG1',1),('uD',2),('uSky',3)): setu(s.pl,a,b)
            s.vaoE.render(moderngl.TRIANGLES,3); acc=acc+np.frombuffer(s.lt.read(),'f4').reshape(h,w,4)[::-1,:,:3]
        acc=acc/n; s.lin=acc
        if raw: return acc
        s.lt.write(np.dstack([acc[::-1],np.ones((h,w),'f4')]).astype('f4').tobytes()); s.fp.use(); s.lt.use(0)
        for a,b in (('uT',0),('ev',ev or s.ev),('uPost',(0,0,0,s.sat)),('uGrade',s.grade),('uToe',s.toe)): setu(s.gp,a,b)
        s.vaoP.render(moderngl.TRIANGLES,3); o=np.frombuffer(s.pt.read(),'f4').reshape(h,w,4)[::-1,:,:3]; return (np.clip(o,0,1)[...,::-1]*255+.5).astype(np.uint8)
    rs=-1; ev=.30; sat=1.2; grade=(.95,1.0,1.11,.85); toe=.85
