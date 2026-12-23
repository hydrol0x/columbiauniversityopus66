"""plane.py OUT.jpg "MAT x y h yaw pitch fov [r,g,b]" ... : one flat ground plane drawn with the worktree's real gbuffer.frag and a simple overcast light, no engine, about a second a view.
env: REPO, SIZE=960x540, N=samples, TEX=2048, DIR=other shader dir"""
import os,re,sys,math,numpy as np,cv2,moderngl,time
R=os.environ.get('REPO','/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4c1237d7519643c6'); W,H=map(int,os.environ.get('SIZE','960x540').split('x')); NS=int(os.environ.get('N','8')); TS=int(os.environ.get('TEX','2048')); SD=os.environ.get('DIR',R+'/shaders'); TD=os.environ.get('TDIR',R+'/assets/textures')
wh=open(os.environ.get('WH',R+'/src/world.h')).read(); names=[]; val={}; k=0
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',wh),re.S).group(1).split(','):
    t=t.strip()
    if not t: continue
    n,*e=[q.strip() for q in t.split('=')]
    if e: k=val[e[0]]
    val[n]=k; k+=1
w=open(os.environ.get('WC',R+'/src/world.cpp')).read(); lay=re.search(r'kLayerName\[N_LAYERS\] = \{(.*?)\};',w,re.S).group(1); LN=re.findall(r'"(\w+)"',lay)
val['L_HEDGE']=val['M_LAYERS']; m=re.search(r'enum \{ (L_HEDGE.*?)\}',wh).group(1); q=val['M_LAYERS']
for t in m.split(','): n=t.split('=')[0].strip(); val[n]=q; q+=1
body=re.search(r'const MatDef kMat\[M_COUNT\] = \{.*?\n(.*?)\n\};',w,re.S).group(1); body=re.sub(r'/\*.*?\*/','',body,flags=re.S); body=re.sub(r'//.*','',body)
rows=[]
for r in re.findall(r'\{([^{}]*)\}',body):
    f=[x.strip() for x in r.split(',')]; l=re.sub(r'Mat\((\w+)\)',r'\1',f[0]); rows.append([val[l]]+[float(x.rstrip('f')) for x in f[1:]])
assert len(rows)==val['M_COUNT'],(len(rows),val['M_COUNT'])
dep=[float(x.strip().rstrip('f')) for x in re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\};',w).group(1).split(',')]; bond=np.array([[float(y) for y in x.split(',')] for x in re.findall(r'\{([\d, ]+)\}',re.search(r'kBond\[N_LAYERS\]\[2\] = \{(.*?)\};',w).group(1))]); bond=np.vstack([bond,np.zeros((40,2))])
views=[a.split() for a in sys.argv[2:]]; used=sorted({rows[val['M_'+v[0]]][0] for v in views}|{23,9})
ctx=moderngl.create_standalone_context(backend='egl')
MT=np.zeros((len(rows),3,4),'f4')
for i,r in enumerate(rows): MT[i]=[[r[5],r[6],r[7],used.index(r[0]) if r[0] in used else 0],[1/r[1],r[2],r[3],r[4]],[r[8],dep[r[0]],*bond[r[0]]]]
def s2l(c): c=c/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def load(i):
    n=f'{TD}/{i:02d}_{LN[i]}_'; c=cv2.imread(n+'c.jpg')[...,::-1]; h=cv2.imread(n+'h.jpg',0); q=cv2.imread(n+'n.jpg')[...,::-1]
    if h is None: h=np.full(c.shape[:2],255,np.uint8)
    f=lambda x:cv2.resize(x,(TS,TS),interpolation=cv2.INTER_AREA) if x.shape[0]!=TS else x
    c,h,q=f(c),f(h),f(q); return np.dstack([c,h]),np.dstack([q[...,2],q[...,1],q[...,2],q[...,0]])
L=[load(i) for i in used]; TA=ctx.texture_array((TS,TS,len(used)),4,np.stack([np.dstack([s2l(np.arange(256.))[l[0][...,:3]],l[0][...,3]/255.]).astype('f2') for l in L]).tobytes(),dtype='f2'); TN=ctx.texture_array((TS,TS,len(used)),4,np.stack([l[1] for l in L]).tobytes())
for t in (TA,TN): t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=8; t.repeat_x=t.repeat_y=True
TM=ctx.texture((3,len(rows)),4,MT.tobytes(),dtype='f4'); TM.filter=(moderngl.NEAREST,moderngl.NEAREST); GZ=ctx.texture((1,1),4,np.zeros(4,'f4').tobytes(),dtype='f4')
def src(f): return '\n'.join(src(re.match(r'#include "(.*)"',l).group(1)) if l.startswith('#include "') else l for l in open(SD+'/'+f).read().split('\n'))
rcf=os.environ.get('RC')
if rcf:
    rc=open(os.environ.get('RC',R+'/src/render.cpp')).read(); mm=re.search(r'"const int (GLASS=.*?);\\n", (.*?)\);',rc,re.S); ks=[x.split('=')[0] for x in mm.group(1).split(',')]; vs=[x.strip() for x in mm.group(2).split(',')]; ids='const int '+','.join(f'{a}={val[b]}' for a,b in zip(ks,vs))+';\n'
else: ids='const int '+','.join(f'{a}={val[b]}' for a,b in re.findall(r'ID\((\w+), *(\w+)\)',open(R+'/src/shader_ids.inc').read()))+';\n'
# the layer number is an index into the small array here, so the weathering lookup of layer 23 must follow
fs=src('gbuffer.frag').replace(', 23.)',', @23.)').replace('2.6, 9.)',f'2.6, {used.index(9)}.)').replace(', @23.)',f', {used.index(23)}.)'); fr=src('frame.glsl')
P=ctx.program(vertex_shader='#version 410 core\n'+ids+fr+src('gbuffer.vert'),fragment_shader='#version 410 core\n'+ids+fr+fs)
LF='''#version 410 core
'''+fr+'''
uniform sampler2D g0,g1; uniform sampler2D dz; uniform float SUN; in vec2 uvv; out vec4 o;
vec3 sky(vec3 d){ float z=max(d.z,0.); return vec3(.98,1.,1.045)*(.62+.75*z); }
void main(){ vec4 a=texture(g0,uvv),b=texture(g1,uvv); float d=texture(dz,uvv).r; if(d>=1.){o=vec4(sky(vec3(0,0,.1)),1);return;} vec3 Pp=worldPos(uvv,d),V=normalize(uCam.xyz-Pp),N=octDec(b.xy),alb=a.rgb*a.rgb; float rough=b.z,ao=a.a; if (dot(N, V) < .02) N = normalize(N + V * (.02 - dot(N, V)));
 vec3 E=vec3(.98,1.,1.045)*(.62*.5*(1.+N.z)+.75*(.333+.44*N.z)*.9)+vec3(.05)*(1.-N.z); vec3 mb=max(vec3(ao),((ao*(2.0404*alb-.3324)+(-4.7951*alb+.6417))*ao+(2.7552*alb+.6903))*ao); vec3 c=E*alb*mb;
 float nv=sat(dot(N,V)); vec4 r=rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a004=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 ab=vec2(-1.04,1.04)*a004+r.zw; vec3 sp=vec3(.04)*ab.x+ab.y; vec3 Rr=reflect(-V,N); Rr=normalize(mix(Rr,N,rough*rough*.5)); float so=sat(pow(nv+ao,exp2(-16.*rough-1.))-1.+ao); c+=mix(vec3(.12),sky(vec3(Rr.xy,abs(Rr.z))),smoothstep(-.12,.06,Rr.z)*.85)*sp*so;
 if(SUN>0.){ vec3 S=normalize(vec3(-.6,-.5,.42)); vec3 Hh=normalize(V+S); float al=max(rough*rough,.004),nl=sat(dot(N,S)),nh=sat(dot(N,Hh)),vh=sat(dot(V,Hh)),a2=al*al,q=nh*nh*(a2-1.)+1.,D=a2/(PI*q*q),G=.5/(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2)+1e-5); c=c*.35+(alb/PI+min(D*G,64.)*(.04+.96*pow(1.-vh,5.)))*nl*vec3(1.,.93,.82)*4.*SUN; }
 o=vec4(c,1); }'''
QL=ctx.program(vertex_shader='#version 410 core\nout vec2 uvv; void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); uvv=p*.5+.5; gl_Position=vec4(p,0,1); }',fragment_shader=LF)
g=[ctx.texture((W,H),4,dtype='f2') for _ in range(3)]; dt=ctx.depth_texture((W,H)); dt.compare_func=''; F0=ctx.framebuffer(g,dt); ot=ctx.texture((W,H),4,dtype='f4'); F1=ctx.framebuffer([ot])
def agx(v):
    M=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]]); v=v@M; v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=v*v; x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; l=(v@np.array([.2126,.7152,.0722]))[...,None]; v=np.maximum(v,0)**1.30*1.03; v=l+(v-l)*1.0
    I=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]]); v=v@I; l=(v@np.array([.2126,.7152,.0722]))[...,None]; s=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); return np.clip(v*(.42+.49*s(.10,.42,l)+.09*s(.82,.96,l)),0,1)
out=[]; EXP=float(os.environ.get('EXP','2.0'))
for v in views:
    t0=time.time(); mat=val['M_'+v[0]]; x,y,h,yaw,pit,fov=map(float,v[1:7]); tint=[float(q) for q in v[7].split(',')] if len(v)>7 else [255,255,255]
    a,b=math.radians(yaw),math.radians(pit); f=np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); r=np.array([math.sin(a),-math.cos(a),0]); u=np.cross(r,f); C=np.array([x,y,h]); V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=r,u,-f; V[:3,3]=-V[:3,:3]@C; n_,f_=.05,600.; t=1/math.tan(math.radians(fov)/2); 
    q=300.; vb=[]
    for px,py in ((-q,-q),(q,-q),(q,q),(-q,-q),(q,q),(-q,q)): vb+=[x+px,y+py,0, 0,0,1,0, x+px,y+py, tint[0]/255,tint[1]/255,tint[2]/255,mat/255, 0,0,1,0]
    va=ctx.vertex_array(P,[(ctx.buffer(np.array(vb,'f4').tobytes()),'3f 4f 2f 4f 4f','aP','aN','aUV','aC','aE')] if 'aN' in P else [(ctx.buffer(np.array(vb,'f4').tobytes()),'3f 4f 2f 4f 4f','aP','aN','aUV','aC','aE')]); acc=0
    for s in range(NS):
        jx,jy=((s*.7548776662+.5)%1-.5)*2/W,((s*.5698402910+.5)%1-.5)*2/H; A=np.zeros((4,4)); A[0,0]=t*H/W; A[1,1]=t; A[2,2]=(f_+n_)/(n_-f_); A[2,3]=2*f_*n_/(n_-f_); A[3,2]=-1; A[0,2]=-jx; A[1,2]=-jy; VP=A@V; ub=np.zeros(4*4*10+4*4+36+16+28+64,'f4'); I=np.linalg.inv(VP); m4=[VP,I,VP,VP,V,A]+[np.eye(4)]*4; o=0
        for M in m4: ub[o:o+16]=M.T.ravel(); o+=16
        ub[o:o+4]=[x,y,h,0]; ub[o+4:o+8]=[W,H,1/W,1/H]; ub[o+8:o+12]=[-.6/.88,-.5/.88,.42/.88,.0045]; ub[o+12:o+16]=[1,1,1,1 if os.environ.get('SUN') else 0]; o+=16+36+16; ub[o+8:o+12]=[s,float(os.environ.get('WET','0')),0,0]
        UB=ctx.buffer(ub.tobytes()); UB.bind_to_uniform_block(0)
        for nme,tx,k in (('uAlb',TA,0),('uNrm',TN,1),('uMat',TM,2),('uGz',GZ,3)):
            if nme in P: tx.use(k); P[nme]=k
        for nme in P:
            u=P[nme]
            if isinstance(u,moderngl.Uniform) and nme not in('uAlb','uNrm','uMat','uGz') and u.gl_type in(0x8B5E,0x8DC1,0x8B62,0x8DC4): u.value=0 if u.gl_type==0x8DC1 else 12
        if 'uKind' in P: P['uKind']=0
        if 'uGzR' in P: P['uGzR']=(1e9,1e9,1,1)
        F0.use(); F0.clear(depth=1.); ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE); va.render(); g[0].use(4); g[1].use(5); dt.use(6); QL['g0']=4; QL['g1']=5; QL['dz']=6
        if 'SUN' in QL: QL['SUN']=float(os.environ.get('SUN','0'))
        F1.use(); ctx.disable(moderngl.DEPTH_TEST); ctx.vertex_array(QL,[]).render(vertices=3); c=np.frombuffer(ot.read(),'f4').reshape(H,W,4)[::-1,:,:3]; k=c/(1+c); acc=acc+k
    c=acc/NS; c=c/(1-c); im=(agx(c*EXP)*255+.5).astype(np.uint8)[...,::-1].copy(); al=np.frombuffer(g[0].read(),'f2').reshape(H,W,4)[::-1]; print(' '.join(v),'%.1fs'%(time.time()-t0),'median rgb',np.median(im[H//3:].reshape(-1,3),0)[::-1],'mean albedo',(al[H//2:,:,:3].astype('f4')**2).reshape(-1,3).mean(0).round(3),flush=True); cv2.putText(im,' '.join(v),(6,16),0,.45,(0,255,255),1); out.append(im)
nc=int(os.environ.get('COLS','2')); 
while len(out)%nc: out.append(out[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[k:k+nc]) for k in range(0,len(out),nc)]),[cv2.IMWRITE_JPEG_QUALITY,93])
