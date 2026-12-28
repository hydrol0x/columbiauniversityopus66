# small renderer over EGL (llvmpipe): heads in side A's format, shaded much like shaders/face.frag, in a soft neutral light; and buffers (uv, depth, normal)
import sys, struct, zlib, numpy as np, cv2, os
L='/work/face/lab/'; sys.path.insert(0,L+'py'); import moderngl
FA=L+'A/assets/person/face/'
def unpack(path):
    b=open(path,'rb').read(); n,w=struct.unpack('<II',b[:8]); q=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(w,-1).T; return np.cumsum(q,0,dtype=np.uint8).tobytes()[:n]
VT=np.dtype([('p','<3f4'),('n','<u4'),('t','<u4'),('uv','<2u2'),('b','4u1'),('w','4u1'),('x','4u1')])
def un10(n): q=np.stack([n&1023,(n>>10)&1023,(n>>20)&1023],-1).astype(int); q=np.where(q>511,q-1024,q); return (q/511.).astype('f4')
class Bin:
    def __init__(s,path,lod=0):
        r=unpack(path); s.pivot=np.frombuffer(r[8:32],'<f4').reshape(2,3); p=32; n=struct.unpack('<I',r[p:p+4])[0]; p+=4; s.names=[]
        for _ in range(n): l=r[p]; s.names.append(r[p+1:p+1+l].decode()); p+=1+l
        s.look=np.frombuffer(r[p:p+60],'<f4').reshape(5,3).copy(); p+=60; s.r=[]
        for l in range(3):
            c,i,solid,sh=struct.unpack('<IIII',r[p:p+16]); p+=16; v=np.frombuffer(r[p:p+c*36],VT).copy(); p+=c*36; t=np.frombuffer(r[p:p+4*i],'<u4').reshape(-1,3).copy(); p+=4*i; e=np.frombuffer(r[p:p+sh*c*16],'<i2').reshape(sh,c,2,4) if sh else None; p+=sh*c*16; s.r.append((v,t,solid//3,e))
VS='''#version 330
in vec3 p; in vec3 n; in vec3 t; in vec2 uv; in vec4 x; uniform mat4 M; uniform vec3 eye; uniform vec3 pivot[2]; out vec3 P,N,T; out vec2 U; flat out vec4 X0; out vec4 X; out vec3 E;
void main(){ P=p; N=n; T=t; U=uv; X=x; X0=x; E=p-pivot[p.y>0.?0:1]; gl_Position=M*vec4(p,1.); }'''
FS='''#version 330
in vec3 P,N,T; in vec2 U; flat in vec4 X0; in vec4 X; in vec3 E; uniform int mode; uniform vec3 eye,uHair,uBrow,uIris[2]; uniform float uPupil; uniform sampler2D C,H,NN,PO,EY,HA; uniform sampler2D SH; uniform mat4 LM; uniform vec3 Ld,Lc,sky,ground,fill,Fd; uniform float spec,mipb; layout(location=0) out vec4 o;
float ggx(vec3 n,vec3 v,vec3 l,float r){ vec3 h=normalize(v+l); float a=r*r,a2=a*a,nh=max(dot(n,h),0.),nl=max(dot(n,l),0.),nv=max(dot(n,v),1e-3),d=nh*nh*(a2-1.)+1.; float D=a2/(3.14159*d*d),k=(r+1.)*(r+1.)/8.,G=nl/(nl*(1.-k)+k)*1./(nv*(1.-k)+k); float F=.028+.972*pow(1.-max(dot(v,h),0.),5.); return D*G*F*.25; }
float shadow(vec3 p){ vec4 q=LM*vec4(p,1.); vec3 c=q.xyz*.5+.5; float s=0.,w=0.; float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)*6.283; for(int i=0;i<24;i++){ float r=sqrt((float(i)+.5)/24.)*.022,b=a+float(i)*2.39996; vec2 d=vec2(cos(b),sin(b))*r; float z=texture(SH,c.xy+d).r; s+=smoothstep(-.012-r*.8,-.004,z-c.z); w+=1.; } return s/w; }
vec3 light(vec3 n,vec3 alb,float ao,float rough,bool skin){ vec3 v=normalize(eye-P); float h=n.z*.5+.5; vec3 amb=mix(ground,sky,h)*ao+fill*max(dot(n,Fd)*.6+.4,0.)*ao; float nl=dot(n,Ld); float sh=shadow(P+n*.002); vec3 wrap=skin?vec3(.28,.10,.05):vec3(0.); vec3 key=Lc*clamp((nl+wrap)/(1.+wrap),0.,1.)*mix(vec3(sh),vec3(1.),skin?vec3(.10,.03,.01):vec3(0.)); vec3 r=alb*(amb+key);
  r+=spec*(Lc*sh*ggx(n,v,Ld,rough)*3.14+fill*ggx(n,v,normalize(Fd+vec3(0,0,.2)),max(rough,.35))*3.14*ao+mix(ground,sky,clamp(reflect(-v,n).z*.7+.5,0.,1.))*(.028+.35*pow(1.-max(dot(n,v),0.),5.))*(1.-.6*rough)*ao*.6); return r; }
void main(){ int k=int(X.x+.5); if(abs(X.x-float(k))>1e-3) k=X.x<3.5?0:5; vec3 n=normalize(N);
 if(mode==1){ if(k!=0) discard; o=vec4(U,gl_FragCoord.z,1.); return; } if(mode==2){ o=vec4(gl_FragCoord.z,0,0,1); if(k==2||k==3) discard; return; } if(mode==3){ if(k==2||k==3) discard; o=vec4(P,1.); return; }
 if(k==1){ const float LIMB=5.9,CC=8.69,DISC=13.; vec3 p=E*1000.; float r=length(p.yz),cl=smoothstep(6.5,5.5,r); vec3 m=normalize(mix(normalize(p),normalize(p-vec3(CC,0,0)),cl)),v=normalize(eye-P); vec3 d=refract(-v,m,1./1.336); vec2 q=p.yz+d.yz*clamp((DISC-p.x)/min(d.x,-.15),0.,9.); float s=length(q); vec2 e=s>1e-4?q/s:vec2(1,0); float t=clamp((s-uPupil)/(LIMB-uPupil),0.,1.); vec4 f=texture(EY,e*(1.6+t*(LIMB-1.6))/28.+.5); float fib=f.b,ring=f.g,veins=texture(EY,p.yz/28.+.5).r;
  vec3 iris=mix(uIris[0],uIris[1],.42*ring+.38*(1.-t)*(1.-t))*(fib*fib*1.05+.05); iris*=1.+.8*clamp(dot(e,-Ld.yz),0.,1.)*t; iris*=smoothstep(uPupil-.12,uPupil+.22,s); iris+=vec3(.0025); vec3 white=mix(vec3(.47,.43,.39),vec3(.42,.28,.24),smoothstep(6.,12.5,abs(p.y))*.7); white=mix(white,vec3(.47,.16,.12),min(1.,veins*1.5)*mix(.25,.6,smoothstep(6.,11.5,abs(p.y)))); float mm=X.w<.5?-p.y:p.y; white=mix(white,vec3(.36,.135,.11)*(.8+.4*fib),smoothstep(7.6,9.4,mm+.5*veins)); white=mix(white,vec3(.22,.208,.204),smoothstep(8.2,5.8,r)*.45); vec3 a=mix(iris,white,smoothstep(4.95,6.45,r+.35*(fib-.5))); float lid=mix(.2,.9,smoothstep(.10,.85,X.y)); float over=smoothstep(5.2,.5,p.z)*mix(1.,.6,smoothstep(6.5,11.,abs(p.y))); a*=mix(.6,1.,over); o=vec4(light(m,a,lid,mix(.115,.07,cl),false),1.); return; }
 if(k==2||k==3){ vec4 h=texture(HA,U); if(h.g<.35) discard; o=vec4(light(n,k==2?uHair*.6:uBrow*(.3+1.6*h.r),.8,.6,false),1.); return; }
 if(k==4){ vec3 vv=normalize(eye-P); n=normalize(n*.5+vec3(1,0,0)*.5); o=vec4(light(n,vec3(.60,.49,.365)*mix(vec3(.16,.10,.08),vec3(1.),X.z*sqrt(X.z)),mix(.4,1.,X.y)*(.25+.75*X.z),.4,false),1.); return; }
 if(k==5){ o=vec4(light(n,vec3(.34,.105,.085)*(.4+.6*X.z),X.y*X.z,.24,false),1.); return; }
 vec3 c=pow(texture(C,U,mipb).rgb,vec3(2.2)); vec4 m=texture(PO,U,mipb),w=texture(NN,U,mipb); vec3 tt=normalize(T-n*dot(T,n)),b=cross(n,tt); vec2 g=m.bg*2.-1.; g+=w.bg*2.-1.; float rough=clamp(m.r+(w.r-.5)*.6,.12,.9); n=normalize(tt*g.x+b*g.y+n*sqrt(max(.04,1.-dot(g,g)))); o=vec4(light(n,c,X.y,rough,true),1.); }'''
_ctx=None
def ctx():
    global _ctx
    if _ctx is None: _ctx=moderngl.create_standalone_context(backend='egl')
    return _ctx
def look(eye,at,fovy,asp,near=.05,far=20.,up=(0,0,1.)):
    f=np.array(at,float)-eye; f/=np.linalg.norm(f); s=np.cross(f,up); s/=np.linalg.norm(s); u=np.cross(s,f); V=np.eye(4); V[0,:3]=s; V[1,:3]=u; V[2,:3]=-f; V[:3,3]=-V[:3,:3]@np.array(eye); t=1/np.tan(np.radians(fovy)/2); P=np.array([[t/asp,0,0,0],[0,t,0,0],[0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]]); return P@V
class Pic:
    cache={}
def tex(im,mip=True):      # im: BGR as cv2 reads it (the shader's m.b = first channel of the engine)
    c=ctx(); im=np.ascontiguousarray(im); t=c.texture(im.shape[1::-1],1 if im.ndim==2 else im.shape[2],im.tobytes(),alignment=1); 
    if mip: t.build_mipmaps(); t.anisotropy=8.
    t.repeat_x=t.repeat_y=False; return t
LIGHTS=dict(neutral=dict(Ld=(.55,.35,.75),Lc=(.42,.42,.42),sky=(.62,.62,.62),ground=(.30,.30,.30),fill=(.30,.30,.30),Fd=(1,0,.1)),flat=dict(Ld=(.8,0,.6),Lc=(.15,.15,.15),sky=(.7,.7,.7),ground=(.5,.5,.5),fill=(.25,.25,.25),Fd=(1,0,0)),side=dict(Ld=(.3,.8,.5),Lc=(.9,.9,.9),sky=(.4,.4,.4),ground=(.2,.2,.2),fill=(.1,.1,.1),Fd=(1,0,0)))
_kept={}
def keep(k,f):
    if not isinstance(k,str): return f()
    if k not in _kept: _kept[k]=f()
    return _kept[k]
class Head:
    """what is drawn of one person: a mesh in the format, its pictures (BGR arrays or paths)"""
    def __init__(s,b,c,n=None,h=None,lod=0,gaze=None):
        s.b=b if isinstance(b,Bin) else Bin(b); r=lambda q,d: d if q is None else (cv2.imread(q) if isinstance(q,str) else q)
        s.C=keep(c,lambda:tex(r(c,None)[...,::-1])); s.N=keep(n,lambda:tex(r(n,np.full((4,4,3),128,np.uint8)))); s.v,s.t,s.solid,s.e=s.b.r[lod]; s.extra=[]
    def free(s):
        for t in (s.C,s.N):
            if t not in _kept.values(): t.release()
    def verts(s,mien={}):
        v=s.v; p=v['p'].astype('f4').copy(); n=un10(v['n']).copy()
        for k,a in mien.items(): i=s.b.names.index(k); p+=s.e[i][:,0,:3]*(a*2e-6); n+=s.e[i][:,1,:3]*(a/16383.)
        return p,n
_prog=None; _pore=None
def prog():
    global _prog,_pore
    if _prog is None: _prog=ctx().program(vertex_shader=VS,fragment_shader=FS); _pore=[tex(cv2.imread(FA+f)) for f in ('skin_n.jpg','fine_0eye_n.jpg','fine_1hair_n.jpg')]
    return _prog
def setu(p,k,v):
    if k in p: 
        u=p[k]
        if isinstance(v,np.ndarray): u.write(v.astype('f4').tobytes())
        else: u.value=v
def draw(h,M,eye,size,light='neutral',mien={},ss=2,mode=0,bg=(.52,.55,.58),spec=1.,extra=(),mats=None):
    """-> linear light, H x W x 4 (float)"""
    c=ctx(); p=prog(); w,hh=size[0]*ss,size[1]*ss; P,N=h.verts(mien) if mats is None else mats; X=h.v['x'].astype('f4'); X[:,1:]/=255.; U=h.v['uv'].astype('f4')/65535.
    d=np.concatenate([P,N,un10(h.v['t']),U,X],1).astype('f4'); vb=c.buffer(d.tobytes()); ib=c.buffer(h.t.astype('u4').tobytes()); va=c.vertex_array(p,[(vb,'3f 3f 3f 2f 4f','p','n','t','uv','x')] if False else [(vb,'3f 3f 3f 2f 4f','p','n','t','uv','x')],ib,skip_errors=True); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE)
    l=LIGHTS[light] if isinstance(light,str) else light; Ld=np.array(l['Ld'],float); Ld/=np.linalg.norm(Ld); mid=np.array([0,0,1.62]); lm=np.eye(4); f=-Ld; s=np.cross(f,[0,0,1.]); s/=np.linalg.norm(s); u=np.cross(s,f); R=.24; lm[0,:3]=s/R; lm[1,:3]=u/R; lm[2,:3]=f/R; lm[:3,3]=-lm[:3,:3]@mid
    for k,v in dict(LM=lm.T,Ld=Ld,Lc=np.array(l['Lc']),sky=np.array(l['sky']),ground=np.array(l['ground']),fill=np.array(l['fill']),Fd=np.array(l['Fd'],float)/np.linalg.norm(l['Fd']),eye=np.array(eye,float),pivot=np.array(h.b.pivot),uHair=h.b.look[1],uBrow=h.b.look[2],uIris=h.b.look[3:5],uPupil=2.0,spec=spec,mipb=float(-np.log2(ss)*0),C=0,NN=1,PO=2,EY=3,HA=4,SH=5).items(): setu(p,k,v)
    tt=c.depth_texture((1024,1024)); sf=c.framebuffer(depth_attachment=tt); sf.use(); sf.clear(depth=1.); setu(p,'M',lm.T); setu(p,'mode',2); va.render()
    for e in extra: e.shadow(lm)
    tt.compare_func=''; tt.repeat_x=tt.repeat_y=False; ct=c.renderbuffer((w,hh),4,dtype='f4'); dr=c.depth_renderbuffer((w,hh)); fb=c.framebuffer([ct],dr); fb.use(); fb.clear(*(bg if mode==0 else (0,0,0)),0. if mode else 1.,depth=1.); h.C.use(0); h.N.use(1); [t.use(2+i) for i,t in enumerate(_pore)]; tt.use(5); setu(p,'M',M.T); setu(p,'mode',mode); va.render()
    if mode==0:
        for e in extra: e.draw(M,np.array(eye,float),l,Ld,lm,tt)
    a=np.frombuffer(fb.read(components=4,dtype='f4'),'f4').reshape(hh,w,4)[::-1]
    for q in (va,vb,ib,sf,tt,fb,ct,dr): q.release()
    return cv2.resize(a,size,interpolation=cv2.INTER_AREA) if ss>1 and mode==0 else a.copy()
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def lin(x): x=np.asarray(x,np.float32); return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype(np.float32)
def b8(x): return np.clip(np.round(x*255),0,255).astype(np.uint8)
def view(yaw=0,pitch=0,dist=.9,fov=22.,at=(0.0,0,1.62),asp=1.):
    a,b=np.radians(yaw),np.radians(pitch); e=np.array(at)+dist*np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]); return look(e,at,fov,asp),e
