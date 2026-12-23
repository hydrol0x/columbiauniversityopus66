"""Offline shading of window glass from the dumps of dump.sh (engine shaders, no engine). shade.py OUT.jpg NAME [NAME..]"""
import sys,os,re,struct,numpy as np,cv2,moderngl
T='/tmp/claude-0/s/948675706019/scratchpad/texglass/'; R=os.environ.get('REPO','/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab7e04f6c18c6f8d2'); S='/tmp/claude-0/s/948675706019/scratchpad/'
def names():
    s=re.sub(r'//.*','',open(R+'/src/world.h').read()); o={}; k=0
    for t in re.search(r'enum Mat[^{]*\{(.*?)\}',s,re.S).group(1).split(','):
        n=t.strip().split('=')[0].strip()
        if n and n not in('M_LAYERS','M_COUNT'): o[n]=k; k+=1
    return o
M=names()
_rc=open(R+'/src/render.cpp').read(); _l=[l for l in _rc.split('\n') if 'snprintf(ids' in l][0]; IDS=dict(zip([x.split('=')[0].split()[-1] for x in _l.split('"')[1].split(',')],[x.strip()[2:].rstrip(');') for x in _l.split('"')[2].split(',')[1:]]))
HEAD='#version 410 core\n#define WEB 0\nconst int '+','.join(f'{a}={M["M_"+b]}' for a,b in IDS.items())+';\n'
def src(f,d=0):
    o=''
    for l in open(R+'/shaders/'+f).read().split('\n'): o+=src(l[10:l.rindex('"')],d+1) if l.startswith('#include "') else l+'\n'
    return o
VS='#version 410 core\nout vec2 vUV; void main() { vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); vUV = p * .5 + .5; gl_Position = vec4(p, 1., 1.); }'
ctx=moderngl.create_context(standalone=True,backend='egl')
def tilt():      # the lines of gbuffer.frag that put the sashes out of line
    g=open(R+'/shaders/gbuffer.frag').read(); a=g.index('if (mat == GLASS || mat == CURTAIN || mat == LITROOM) { shadeGlass'); a=g.index('#ifdef INST',a); return g[g.index('\n',a)+1:g.index('#endif',a)]
def prog(inst):
    fs=HEAD+('#define INST\n' if inst else '')+src('frame.glsl')+'''in vec2 vUV; uniform sampler2D P0,P1,P2,P3,P4; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; uniform sampler2DArray uAlb,uNrm; uniform sampler2D uMat;
vec3 vP,vN,vL; vec2 vUV_; vec4 vC,vE,vI,vIC;
'''+open(R+'/shaders/facade.glsl').read()+'''
void main(){ ivec2 q=ivec2(gl_FragCoord.xy); vec4 a=texelFetch(P0,q,0); if(a.w<.5) discard; bool in_=a.w>999.; int mat=int(mod(a.w,1000.)+.5);
#ifdef INST
 if(!in_) discard;
#else
 if(in_) discard;
#endif
 if(!(mat==GLASS||mat==CURTAIN||mat==LITROOM)) discard;
 vec4 b=texelFetch(P1,q,0),c=texelFetch(P2,q,0),d=texelFetch(P3,q,0),e=texelFetch(P4,q,0); vP=a.xyz; vN=b.xyz; vI=vec4(c.xyz,0.); vL=vec3(c.w,d.xy); vE=vec4(d.z,e.x,e.y,d.w); vC=vec4(1.);
 vec3 N=normalize(vN),V=normalize(uCam.xyz-vP); float dist=length(uCam.xyz-vP); vec3 gN=N,alb,emit; float rough,ao; vec3 T=normalize(vec3(-N.y,N.x,0)),B=cross(N,T);
 if(vL.y>200.){vI.w=vL.y;vL.y=0.;}
 #EXTRA
 shadeGlass(mat,N,V,dist,alb,rough,emit,ao);
#ifdef INST
 { '''+tilt()+''' }
#endif
 if(vE.z<.002) emit=alb*(vec3(1.,.77,.43)*(vE.x*vE.x*(1.+7.*step(.99,vE.w))*(2.6+LAMPS*680.))+INTERIOR*vE.y*vE.y*.9*vec3(.95,1.,1.05));
 o0=vec4(sqrt(sat3(alb)),ao); o1=vec4(octEnc(N),rough,1.); o2=vec4(emit,1.); }'''
    x=os.environ.get('EXTRA',''); fs=fs.replace('#EXTRA',x); 
    try: return ctx.program(vertex_shader=VS,fragment_shader=fs)
    except Exception as e: L=fs.split('\n'); print('\n'.join(l+'   >> '+L[int(re.match(r'0:(\d+)',l).group(1))-1][:200] for l in str(e).split('\n') if 'error' in l and l.startswith('0:'))); sys.exit(1)
def rd(f):
    b=open(f,'rb').read(); p=0; o={}
    while p<len(b): n=b[p:p+16].split(b'\0')[0].decode(); w,h,c=struct.unpack('<3i',b[p+16:p+28]); p+=28; o[n]=np.frombuffer(b,'<f4',w*h*c,p).reshape(h,w,c); p+=w*h*c*4
    return o
def tx(a,lin=False,mips=False):
    h,w,c=a.shape; t=ctx.texture((w,h),c,a.astype('<f4').tobytes(),dtype='f4'); t.filter=(moderngl.LINEAR,)*2 if lin else (moderngl.NEAREST,)*2
    if mips: t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
    return t
class Frame: pass
_w={}
def world(sk):
    if 'w' not in _w:
        d=rd(T+'d/world.dmp'); _w['w']=[tx(d[k],k!='hgt') for k in('hgt','wall','roof')]
        for t in _w['w']: t.repeat_x=t.repeat_y=False
    if sk not in _w:
        d=rd(T+f'd/sky_{sk}.dmp'); s=tx(d['sky'],True,True); s.repeat_x=True; s.repeat_y=False; v={}
        for k,a in d.items():
            if '_' in k and k!='sky': nz=int(k.split('_')[1]); t=ctx.texture3d((a.shape[1],a.shape[0]//nz,nz),a.shape[2],a.astype('<f4').tobytes(),dtype='f4'); t.filter=(moderngl.LINEAR,)*2; t.repeat_x=t.repeat_y=t.repeat_z=False; v[k.split('_')[0]]=t
        _w[sk]=(s,v)
    return _w['w'],_w[sk]
P=None
def progs():
    global P
    P=dict(s=prog(False),i=prog(True),m=ctx.program(vertex_shader=VS,fragment_shader=HEAD+src('frame.glsl')+src('mirror.frag')),post=ctx.program(vertex_shader=VS,fragment_shader=HEAD+src('frame.glsl')+src('post.frag')),
     mix=ctx.program(vertex_shader=VS,fragment_shader=HEAD+src('frame.glsl')+'in vec2 vUV; out vec4 o; uniform sampler2D uBase,uE,uM,uDepth,P0; uniform vec3 uW; void main(){ ivec2 q=ivec2(gl_FragCoord.xy); float d=texelFetch(uDepth,q,0).r; vec3 P=worldPos(vUV,d); float dist=length(uCam.xyz-P); float h0=uCam.z-uFog.z,h1=P.z-uFog.z,k=uFog.y,dh=(h1-h0)*k,od=uFog.x*dist*exp(-max(h0,-20.)*k)*(abs(dh)>1e-3?(1.-exp(-dh))/dh:1.); float mt=mod(texelFetch(P0,q,0).w,1000.)+.5; int mm=int(mt); vec3 bb=texelFetch(uBase,q,0).rgb; if(mm==GLASS||mm==CURTAIN||mm==LITROOM) bb=min(bb,vec3(4.5,4.8,5.2)*(1.-exp(-od))); o=vec4(uW.x*bb+exp(-od)*uW.y*texelFetch(uE,q,0).rgb+uW.z*texelFetch(uM,q,0).rgb,1.); }'))
    P['down']=ctx.program(vertex_shader=VS,fragment_shader=HEAD+src('frame.glsl')+src('down.frag')); P['up']=ctx.program(vertex_shader=VS,fragment_shader=HEAD+src('frame.glsl')+src('up.frag'))
    for p in P.values():
        if 'Frame' in p: p['Frame'].binding=0
vao={}
def draw(p,fbo,tex={},uni={}):
    fbo.use(); k=0
    for n,t in tex.items():
        if n in p: t.use(k); p[n].value=k; k+=1
    for n,v in uni.items():
        if n in p: p[n].value=v
    if id(p) not in vao: vao[id(p)]=ctx.vertex_array(p,[])
    vao[id(p)].render(moderngl.TRIANGLES,3)
def bloom(t,w,h):
    b=[]; f=[]
    for k in range(6): w=max(2,w//2); h=max(2,h//2); x=ctx.texture((w,h),4,dtype='f2'); x.filter=(moderngl.LINEAR,)*2; x.repeat_x=x.repeat_y=False; b.append(x); f.append(ctx.framebuffer([x])); draw(P['down'],f[k],dict(uTex=b[k-1] if k else t))
    ctx.enable(moderngl.BLEND); ctx.blend_func=moderngl.ONE,moderngl.SRC_ALPHA
    for k in range(4,-1,-1): draw(P['up'],f[k],dict(uTex=b[k+1]))
    ctx.disable(moderngl.BLEND); return b[0]
def load(n):
    f=Frame(); d=rd(T+f'd/{n}.dmp'); f.d=d; f.h,f.w=d['base'].shape[:2]; f.par=d['par'].reshape(-1,21); i=f.par[:,0].astype(int); f.t=[]
    for k in range(5): a=np.zeros((f.h*f.w,4),'f4'); a[i]=f.par[:,1+4*k:5+4*k]; f.t.append(tx(a.reshape(f.h,f.w,4)))
    f.dep=tx(d['depth']); f.base=tx(d['base']); f.ssr=tx(d['ssr'],True); f.bloom=tx(d['bloom'],True); f.lum=tx(d['lum']); f.post=d['post'].ravel(); f.ubo=ctx.buffer(d['ubo'].ravel().astype('<f4').tobytes()); f.mat=np.zeros(f.h*f.w,int)-1; f.mat[i]=np.round(f.par[:,4]).astype(int)%1000; f.mat=f.mat.reshape(f.h,f.w)[::-1]
    return f
def shade(f,sk,w=(1,1,1)):
    if P is None: progs()
    (hg,wl,rf),(sky,vol)=world(sk); f.ubo.bind_to_uniform_block(0); sz=(f.w,f.h); g=[ctx.texture(sz,4,dtype='f4') for _ in range(5)]
    for t in g: t.filter=(moderngl.NEAREST,)*2
    fb=ctx.framebuffer(g[:3]); fb.clear(); pp={f'P{k}':f.t[k] for k in range(5)}
    for k in 'si': draw(P[k],fb,pp)
    fm=ctx.framebuffer([g[3]]); fm.clear(); vv={'u'+k:t for k,t in vol.items()}
    draw(P['m'],fm,dict(uDepth=f.dep,uG0=g[0],uG1=g[1],uSSR=f.ssr,uHgt=hg,uWall=wl,uRoof=rf,uSky=sky,**vv),dict(uMap=tuple(f.post[9:13])))
    fx=ctx.framebuffer([g[4]]); draw(P['mix'],fx,dict(uBase=f.base,uE=g[2],uM=g[3],uDepth=f.dep,P0=f.t[0]),dict(uW=w))
    f.hdr=np.frombuffer(g[4].read(),'f4').reshape(f.h,f.w,4)[::-1,:,:3]; f.emit=np.frombuffer(g[2].read(),'f4').reshape(f.h,f.w,4)[::-1,:,:3]; f.mir=np.frombuffer(g[3].read(),'f4').reshape(f.h,f.w,4)[::-1,:,:3]
    g[4].filter=(moderngl.LINEAR,)*2; g[4].repeat_x=g[4].repeat_y=False; BL=bloom(g[4],f.w,f.h); f.bl=BL
    o=ctx.texture(sz,4); fo=ctx.framebuffer([o]); draw(P['post'],fo,dict(uTex=g[4],uBloom=BL,uLum=f.lum),dict(uGrade=tuple(f.post[:4]),uToe=float(f.post[4]),uPost=tuple(f.post[5:9]))); r=np.frombuffer(o.read(),'u1').reshape(f.h,f.w,4)[::-1,:,2::-1].copy()
    for x in g+[o,fb,fm,fx,fo]: x.release()
    return r
def film(s):
    sys.path.insert(0,R+'/tools'); import video_match as v; return v.undistort(cv2.imread(S+f'all/f_{int(s)//2+1:04d}.jpg'),v.FOV,v.K1)
