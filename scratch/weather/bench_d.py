"""bench.py OUT.jpg [D]: shaders/weather.glsl alone, offline: rows = wall under a coping (up), front of a ledge (nothing above), top; columns = classes. D: camera distance (m). Prints mean colour factor and Lab spreads in the bands of score.py"""
import moderngl,sys,re,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-abe7721b2ac920149/'; T=R+'assets/textures/11_copper_'
out=sys.argv[1]; D=float(sys.argv[2]) if len(sys.argv)>2 else 4.
c=cv2.imread(T+'c.jpg')[...,::-1].astype(np.float32)/255; h=cv2.imread(T+'h.jpg',0).astype(np.float32)/255; lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); tex=np.dstack([lin,h]).astype('f4')
ctx=moderngl.create_context(standalone=True,backend='egl'); t=ctx.texture_array((2048,2048,1),4,tex.tobytes(),dtype='f4'); t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=8; t.repeat_x=t.repeat_y=True
fr=open(R+'shaders/frame.glsl').read(); need=[l for l in fr.split('\n') if re.match(r'(float|vec2) (hash\w+|vnoise)\(',l)]
gb=open(R+'shaders/gbuffer.frag').read(); sp=gb[gb.index('float spots('):gb.index('#include "stone.glsl"')]; w=open(R+'shaders/weather.glsl').read().replace(', 11.)',', 0.)')
FS='''#version 330
#define DMIN 90
in vec2 uv; out vec4 o; uniform sampler2DArray uAlb; uniform sampler2D uGz; uniform vec4 uGzR; uniform float D, F; uniform int row, col; vec2 uRes=vec2(1920,1080); mat4 uProj=mat4(F); vec3 vP=vec3(0); vec4 vE=vec4(1.,0.,1.,0.); vec4 gEd=vec4(1000);
const int SUNDIALM=100,FOUNT=101,KERB=102,STEPM=103,STEPPINK=104,SLATEM=105,CONCR=1,PINKGRAN=2,GRAN=3,PALEGR=4,QUARRY=5,WINGB=5,PRECAST=5,ECBRICK=5,CHAPELB=5,STACKB=5,PALEBR=5,SCHISTM=5,RUBBLE=5,BLUEST=5; bool isMetal(int m){return false;} bool paleMat(int m){return false;} float sat(float x){return clamp(x,0.,1.);}
'''+'\n'.join(need)+'\n'+sp+w+'''
void main(){ vec2 q=uv*vec2(3.0,2.0); float up=2.0-q.y; vec3 n=row==2?vec3(0,0,1):vec3(0,-1,0); q.x+=float(col)*7.7; q.y+=float(row)*3.1;
 vP=row==2?vec3(q,0.):vec3(q.x,0.,q.y); gIn=vec4(99.); if(row==3){ float u=mod(up,.4); gEd=vec4((1.-uv.x)*3.,uv.x*3.,u,.4-u); } if(row==0) gIn=vec4(99.,uv.x*3.,up,uv.y*2.); if(row==1){ gEd=vec4((1.-uv.x)*3.,uv.x*3.,up,1000.); gIn.w=uv.y*2.; } if(row==2) gEd=vec4((1.-uv.x)*3.,uv.x*3.,(1.-uv.y)*2.,uv.y*2.);
 vec3 a=vec3(1.); float r=.6; int mat=col==3?CONCR:col==2?PINKGRAN:col==1?GRAN:0; if(col==3) vE.w=.012; weather(col==3?0:mat,col==4,col==0||col==3,n,D,row==3?5.:row==2?.5:uv.y*2.,row==0?abs(uv.x*3.-1.6):9.,1.,a,r); o=vec4(a,1.); }'''
P=ctx.program(vertex_shader='#version 330\nout vec2 uv; void main(){ vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1); uv=p; gl_Position=vec4(p*2.-1.,0,1); }',fragment_shader=FS)
f=1.9; ppm=f*540/D; W,H=int(3*ppm),int(2*ppm); fb=ctx.framebuffer([ctx.texture((W,H),4,dtype='f4')]); fb.use(); t.use(0); va=ctx.vertex_array(P,[]); 
for k,v in (('D',D),('F',f)):
    if k in P: P[k].value=v
BASE=np.array([[.42,.38,.31],[.34,.33,.31],[.36,.29,.26],[.42,.38,.33],[.21,.10,.07]]); N='pale granite pink clean brick'.split(); g=[]
def lab(x):
    Y=x@[.2126,.7152,.0722]; x=x*.22/np.median(Y); X=x@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]]); X/=[.9505,1,1.089]; q=np.cbrt(X); return np.stack([116*q[...,1]-16,500*(q[...,0]-q[...,1]),200*(q[...,1]-q[...,2])],-1).astype('f4')
for r in range(4):
    L=[]
    for k in range(5):
        P['row'].value=r; P['col'].value=k; fb.clear(); va.render(moderngl.TRIANGLE_STRIP,vertices=4); i=np.frombuffer(fb.read(components=4,dtype='f4'),'f4').reshape(H,W,4)[::-1,:,:3]; x=i*BASE[k]; l=lab(x); a,b,c=[l if s*ppm<.35 else cv2.GaussianBlur(l,(0,0),s*ppm) for s in (.01,.05,.25)]
        print('%-8s %s mean %s  broad %s  medium %s  fine %s'%(N[k],('under coping','front of ledge','top','cornice front')[r],np.round(i.mean((0,1)),3),*[np.round(z.std((0,1)),2) for z in (b-c,a-b,l-a)])); L.append((np.clip(x*1.5,0,1)**(1/2.2)*255).astype('u1')[...,::-1]); L.append(np.zeros((H,6,3),'u1'))
    g+= [np.hstack(L),np.zeros((6,g[0].shape[1] if g else np.hstack(L).shape[1],3),'u1')]
i=np.vstack(g); cv2.imwrite(out,i,[1,90]); print(i.shape)
