# bench.py OUT.jpg SCENE[:arg] ... : draws a test wall or flight with the real gbuffer shader (old = git a1516d8 | new = working tree), overcast light
import sys,re,subprocess,os,numpy as np,cv2,moderngl
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0587d1262d757e37'; T='/tmp/claude-0/s/948675706019/scratchpad/texstone'; OLD='a1516d8'
def rd(p,rev=None): return subprocess.run(['git','-C',W,'show',f'{rev}:{p}'],capture_output=True,text=True,check=True).stdout if rev else open(f'{W}/{p}').read()
def src(f,rev):
    o=[]
    for l in rd('shaders/'+f,rev).split('\n'):
        m=re.match(r'#include "([^"]+)"',l); o.append(src(m[1],rev) if m else l)
    return '\n'.join(o).replace(', 23.)',', 3.)')
def world(rev):
    s=rd('src/world.cpp',rev); h=rd('src/world.h',rev); m=re.search(r'enum Mat[^{]*\{(.*?)\}',h,re.S)[1]; m=re.sub(r'//[^\n]*|/\*.*?\*/','',m,flags=re.S); E={}; n=0
    for t in m.split(','):
        t=t.strip()
        if not t: continue
        if '=' in t: a,b=[x.strip() for x in t.split('=')]; E[a]=E[b] if b in E else int(b); n=E[a]+1
        else: E[t]=n; n+=1
    E.setdefault('L_HEDGE',E.get('M_LAYERS',26)); E.update({t.strip():E['M_LAYERS']+k for k,t in enumerate((re.search(r'enum \{ (L_HEDGE[^}]*)\}',h) or [0,'L_HEDGE'])[1].split(','))}); b=s[s.index('const MatDef kMat'):]; b=b[b.index('{')+1:b.index('\n};')]; b=re.sub(r'/\*.*?\*/|//[^\n]*','',b,flags=re.S); rows=[]
    for r in re.findall(r'\{([^{}]*)\}',b):
        v=[x.strip() for x in r.split(',')]; k=re.sub(r'Mat\((\w+)\)',r'\1',v[0]); rows.append([E[k]]+[float(x.rstrip('f')) for x in v[1:]])
    d=[float(x.strip().rstrip('f')) for x in re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\}',s,re.S)[1].split(',')]; kb=[[float(y) for y in x.split(',')] for x in re.findall(r'\{([\d, ]+)\}',re.search(r'kBond\[N_LAYERS\]\[2\] = \{(.*?)\};',s,re.S)[1])]
    return E,rows,d,kb
def ids(rev,E):
    try: t=rd('src/shader_ids.inc',rev)
    except Exception: t=''
    if t: return 'const int '+','.join('%s=%d'%(a,E[b]) for a,b in re.findall(r'ID\((\w+), (\w+)\)',t))+';'
    r=rd('src/render.cpp',rev); a=r.index('const int GLASS'); fmt=r[a:r.index('\\n"',a)]; args=re.findall(r'M_\w+',r[r.index('\\n"',a):r.index(';',r.index('\\n"',a))])
    for x in args: fmt=fmt.replace('%d',str(E[x]),1)
    return fmt
ctx=moderngl.create_standalone_context(backend='egl',require=410); SZ=2048
def prog(rev):
    E,rows,d,kb=world(rev); fmt=ids(rev,E)
    H='#version 410 core\n#define WEB 0\n'; P={}
    for k,df in (('s',''),('i','#define INST\n')):
        P[k]=ctx.program(vertex_shader=H+df+fmt+'\n'+src('frame.glsl',rev)+src('gbuffer.vert',rev),fragment_shader=H+df+fmt+'\n'+src('frame.glsl',rev)+src('gbuffer.frag',rev))
    m=np.zeros((len(rows),12),np.float32)
    for k,(L,sc,ro,me,ns,cr,cg,cb,fl) in enumerate(rows): b=kb[L] if L<len(kb) else [0,0]; m[k]=[cr,cg,cb,LL.index(L) if L in LL else 3,1/sc,ro,me,ns,fl,d[L],b[0],b[1]]
    tm=ctx.texture((3,len(rows)),4,m.tobytes(),dtype='f4'); tm.filter=(moderngl.NEAREST,)*2; return P,tm,E
def layers(E,rev,L):
    A=ctx.texture_array((SZ,SZ,5),4,dtype="f2"); N=ctx.texture_array((SZ,SZ,5),4)
    import glob
    for l in L:
        g=glob.glob(f'{W}/assets/textures/{l:02d}_*_c.jpg')[0]; nm=os.path.basename(g)[:-6]
        def im(s,fl=1):
            p=f'assets/textures/{nm}_{s}.jpg'; o=f'{T}/out/{nm}_{s}.jpg'
            if rev: b=subprocess.run(['git','-C',W,'show',f'{rev}:{p}'],capture_output=True).stdout; i=cv2.imdecode(np.frombuffer(b,np.uint8),fl)
            else:
                q=f'{T}/pv/{nm}_{s}.jpg'; q=o if os.path.exists(o) else f'{W}/{p}'; i=cv2.imread(q,fl)
            return cv2.resize(i,(SZ,SZ),interpolation=cv2.INTER_AREA)
        c=im('c')[...,::-1]; h=im('h',0); n=im('n')[...,::-1]; c=c/255.; c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4); A.write(np.dstack([c,h/255.]).astype('f2').tobytes(),viewport=(0,0,LL.index(l),SZ,SZ,1)); N.write(np.dstack([n[...,2],n[...,1],n[...,2],n[...,0]]).tobytes(),viewport=(0,0,LL.index(l),SZ,SZ,1))
    for t in (A,N): t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=8
    return A,N
def quads(Q,E):      # each: 4 corners, normal, mat name, tint, ex function(p)->(rain m, phase, ao, course cm)
    v=[];idx=[]
    for c,n,mat,ti,ex in Q:
        b=len(v); q=[int(round(x*511)) for x in n]; n10=(q[0]&1023)|(q[1]&1023)<<10|(q[2]&1023)<<20
        for p in c:
            e=ex(p); t=np.array([-n[1],n[0],0.]); uv=(p[0],p[1]) if abs(n[2])>.72 else (float(np.dot(p,t)),p[2])
            v.append((p[0],p[1],p[2],n10,uv[0],uv[1],ti[0],ti[1],ti[2],E[mat],*[int(max(0,min(255,round(x)))) for x in (e[0]*127/8,e[1],e[2],e[3])]))
        idx+=[b,b+1,b+2,b,b+2,b+3]
    dt=np.dtype([('p','f4',3),('n','u4'),('uv','f4',2),('c','u1',4),('e','u1',4)]); a=np.zeros(len(v),dt)
    for i,x in enumerate(v): a[i]=(x[:3],x[3],x[4:6],x[6:10],x[10:14])
    return a,np.array(idx,np.uint32)
def view(cam,yaw,pit,fov,w,h):
    y,p=np.radians(yaw),np.radians(pit); f=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),np.sin(p)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); V=np.eye(4); V[0,:3]=r; V[1,:3]=u; V[2,:3]=-f; V[:3,3]=-V[:3,:3]@np.array(cam); t=1/np.tan(np.radians(fov)/2); n_,f_=.05,400; P=np.zeros((4,4)); P[0,0]=t; P[1,1]=t*w/h; P[2,2]=-(f_+n_)/(f_-n_); P[2,3]=-2*f_*n_/(f_-n_); P[3,2]=-1; return P,V      # fov is horizontal
CACHE={}; LL=(4,5,22,23,25)
def shade(rev,Q,cam,yaw,pit,fov=55.5,w=960,h=540,ss=2,L=(4,5,22,23,25),light=(-.35,-.6,.72)):
    if rev not in CACHE: P,tm,E=prog(rev); CACHE[rev]=(P,tm,E,*layers(E,rev,L))
    P,tm,E,A,N=CACHE[rev]; pr=P['s']; a,ix=quads(Q,E); vb=ctx.buffer(a.tobytes()); ib=ctx.buffer(ix.tobytes())
    names=[('3f 3x4 2f 4f1 4f1',None)]; vao=ctx.vertex_array(pr,[(vb,'3f4 1x4 2f4 4f1 4f1','aP','aUV','aC','aE')],ib)
    from ctypes import c_void_p
    # packed normals are not reachable through moderngl's formats: give them as plain floats
    nb=[]; 
    for c,n,*_ in Q: nb+=[list(n)+[0]]*4
    nbuf=ctx.buffer(np.array(nb,'f4').tobytes()); vao=ctx.vertex_array(pr,[(vb,'3f4 1x4 2f4 4f1 4f1','aP','aUV','aC','aE'),(nbuf,'4f4','aN')],ib)
    PM,V=view(cam,yaw,pit,fov,w,h); W2,H2=w*ss,h*ss; ub=np.zeros(4*4*6+4*4*4+4*(4+9+4+7),'f4'); M=lambda m:m.T.astype('f4').ravel(); VP=PM@V
    for k,m in enumerate((VP,np.linalg.inv(VP),VP,VP,V,PM)): ub[k*16:k*16+16]=M(m)
    o=160; ub[o:o+3]=cam; ub[o+4:o+8]=[W2,H2,1/W2,1/H2]; l=np.array(light)/np.linalg.norm(light); ub[o+8:o+11]=l; ub[o+12:o+16]=[0,0,0,0]
    u=ctx.buffer(ub.tobytes()); pr['Frame'].binding=0; u.bind_to_uniform_block(0); gz=ctx.texture((1,1),1,np.zeros(1,'f4').tobytes(),dtype='f4')
    for i,(nm,t) in enumerate((('uAlb',A),('uNrm',N),('uMat',tm),('uGz',gz))):
        if nm in pr: t.use(i); pr[nm].value=i
    for nm in pr:
        m_=pr[nm]
        if isinstance(m_,moderngl.Uniform) and nm not in ('uAlb','uNrm','uMat','uGz') and m_.gl_type in (0x8B5E,0x8DC1,0x8B5F,0x8B62,0x8DD2): m_.value=8+(m_.gl_type&7)
    if 'uGzR' in pr: pr['uGzR'].value=(-500,-500,.001,.001)
    if 'uKind' in pr: pr['uKind'].value=0
    if 'uLeaf' in pr: pr['uLeaf'].value=0
    tx=[ctx.texture((W2,H2),4,dtype='f4') for _ in range(3)]; fb=ctx.framebuffer(tx,ctx.depth_texture((W2,H2))); fb.use(); fb.clear(0,0,0,0,1); ctx.enable(moderngl.DEPTH_TEST); vao.render()
    g=[np.frombuffer(t.read(),'f4').reshape(H2,W2,4)[::-1] for t in tx]; alb=g[0][...,:3]**2; ao=g[0][...,3:]; e=g[1][...,:2]*2-1; n=np.dstack([e,1-abs(e[...,0])-abs(e[...,1])]); t=np.maximum(-n[...,2],0); n[...,0]+=np.where(n[...,0]>=0,-t,t); n[...,1]+=np.where(n[...,1]>=0,-t,t); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    for t in (*tx,fb.depth_attachment,fb,vb,ib,nbuf,vao,u,gz): t.release()
    E_=(.55+.45*n[...,2:3])*np.array([.93,.98,1.06])*ao+np.maximum(0,(n@l))[...,None]*np.array([1.,.95,.88])*.55; c=alb*E_; hit=g[0].sum(-1)>0; c[~hit]=.8
    c=cv2.resize(c.astype('f4'),(w,h),interpolation=cv2.INTER_AREA); return c
def tone(c,k=1.15): c=np.clip(c*k,0,1); return (np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)*255+.5).astype(np.uint8)[...,::-1]
def wall(mat='M_LIMESTONE',tint=(255,255,255),ch=85,h=8.,w=24.,z0=0.,cornice=None,op=0):
    top=cornice if cornice else h; ph=op; Q=[]; zs=np.arange(z0,h+.01,.5)
    for a,b in zip(zs[:-1],zs[1:]): Q.append(([(-w/2,0,a),(w/2,0,a),(w/2,0,b),(-w/2,0,b)],(0,-1,0),mat,tint,lambda p:(min(top-p[2],16),ph,255,ch)))
    return Q
def flight(mat='M_JURA',tint=(241,232,231),n=8,r=.15,run=.36,w=30.,new=True):
    Q=[]
    for k in range(n):
        z,y=k*r+r,k*run; e=lambda p,k=k:(8.06,(k*2+14)&255,255,185 if new else 0); Q.append(([(-w/2,y,z-r),(w/2,y,z-r),(w/2,y,z),(-w/2,y,z)],(0,-1,0),mat,tint,e)); Q.append(([(-w/2,y,z),(w/2,y,z),(w/2,y+(run if k<n-1 else 6),z),(-w/2,y+(run if k<n-1 else 6),z)],(0,0,1),mat,tint,e))
    return Q
S_={'top':lambda o:(wall(ch=80,h=16,w=40,cornice=9),(0,-9,1.6),90,30),'close':lambda o:(wall(ch=87,h=9),(1.15,-.55,1.72),90,0),
 'miller':lambda o:(wall(ch=87,h=9,op=1),(0,-9,1.6),90,8),'near':lambda o:(wall(ch=87,h=9),(0.3,-1.1,1.5),90,0),'graze':lambda o:(wall(ch=80,h=9),(-6,-1.2,1.6),14,0),'far':lambda o:(wall(ch=80,h=16,w=70),(0,-28,1.6),90,10),'mid':lambda o:(wall(ch=70,h=9),(0,-4,1.6),90,5),
 'clean':lambda o:(wall(ch=2,h=9),(0,-6,1.6),90,8),'terra':lambda o:(wall('M_TERRACOTTA',ch=40,h=9),(0,-5,1.6),90,5),'ash':lambda o:(wall('M_ASHLAR',ch=35,h=9),(0,-5,1.6),90,5),'conc':lambda o:(wall('M_CONCRETE',(214,208,200),0,h=2.2),(0,-3.2,1.6),90,-8),
 'land':lambda o:([([(-15,-57.2,0),(15,-57.2,0),(15,-54.36,0),(-15,-54.36,0)],(0,0,1),'M_JURA',(241,232,231),lambda p:(8.06,40,255,0 if o else 255))],(-4,-55.6,1.7),-4,-22),
 'jj':lambda o:(wall(ch=57,h=16,w=80,op=0),(0,-24,1.6),90,8),
 'marb':lambda o:(wall('M_MARBLE',ch=0,h=3),(0,-1.6,1.3),90,0),'blockm':lambda o:(wall('M_MARBLE',ch=60,h=9),(0,-4,1.6),90,5),
 'stepn':lambda o:(flight(new=not o),(0,-1.2,1.7),90,-32),'stepf':lambda o:(flight(new=not o,n=12),(0,-6,1.7),90,-6)}
if __name__=='__main__':
    out=sys.argv[1]; R=[]
    for s in sys.argv[2:]:
        ims=[]
        for rev in (OLD,None): Q,cam,yaw,pit=S_[s](rev); c=shade(rev,Q,cam,yaw,pit); ims.append(tone(c)); m=c[c.max(-1)<.79].mean(0) if (c.max(-1)<.79).any() else c.mean((0,1)); g=c.mean(-1); print(s,'old' if rev else 'new','mean',np.round(m,3))
        i=np.hstack(ims).copy(); cv2.putText(i,s+' old | new',(8,22),0,.7,(0,0,255),2); R.append(i)
    cv2.imwrite(out,np.vstack(R),[cv2.IMWRITE_JPEG_QUALITY,93])
