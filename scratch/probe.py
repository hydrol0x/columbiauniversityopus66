import sys,os,cv2,numpy as np,json,re
W='/home/user/columbiauniversityopus66/.claude/worktrees/mrg/'; sys.path.insert(0,W+'tools'); import video_match as v
os.environ['FILMCAM']='0'; os.environ['NOPICS']='1'; S='/tmp/claude-0/s/948675706019/scratchpad/'; L=json.load(open(S+'refvid/lens.json'))
s=open(W+'src/world.h').read(); e=[x for x in re.findall(r'\b([LM]_\w+)',s[s.index('enum'):s.index('M_COUNT')])]; names=[]; [names.append(x[2:]) for x in e if x not in names and x!='M_LAYERS' and x[2:] not in names]
T=json.load(open(S+'poses_pool.json')); D={f:json.load(open(S+f'refvid/{f}.poses.json')) for f in ('drone1','drone2')}
def views(q):
    out=[]
    for a in q:
        f,k=a.split(':'); v.FOV,v.K1,v.K2=L[f]
        if f=='tour': i=cv2.imread(S+f'all/f_{int(k)//2+1:04d}.jpg'); p=next(T[x] for x in T if int(float(x))==int(k)); l=v.light(k)
        else: i=cv2.resize(cv2.imread(S+f'refvid/{f}/f_{int(k)//2+1:04d}.jpg'),(640,360),interpolation=cv2.INTER_AREA); p=D[f][k]; l='overcast'
        out.append((a,v.undistort(i,v.FOV,v.K1),p[:6],l))
    return out
lin=lambda x:cv2.GaussianBlur((x[...,::-1]/255.)**2.2,(0,0),3); Y=np.array([.2126,.7152,.0722])
def stat(film,w,mats):
    m=w.id[...,0].astype(int)-1 if w.id.ndim==3 else w.id.astype(int); a,b=lin(film),lin(w.rgb); ya,yb=a@Y,b@Y; u=m.astype(np.uint8); ok=(ya>.008)&(yb>.008)&(ya<.8)&(yb<.8)&(cv2.erode(u,np.ones((7,7)))==cv2.dilate(u,np.ones((7,7)))); q=np.log2(np.maximum(yb,1e-5)/np.maximum(ya,1e-5))
    wl=ok&np.isin(m,[names.index(x) for x in ('LIMESTONE','BRICK_HALL','BRICK_CHAPEL','BRICK_RED','PALESTONE','ASHLAR')]); nz=w.id[...,3]/127.5-1; wl&=np.abs(nz)<.3; ref=np.median(q[wl]) if wl.sum()>800 else np.nan; R={}
    for x in mats:
        t=ok&(m==names.index(x))&(nz>.7)
        if t.sum()>400: ma,mb=np.median(a[t],0),np.median(b[t],0); R[x]=(np.median(q[t])-ref,np.log2(mb[0]/mb[1])-np.log2(ma[0]/ma[1]),np.log2(mb[2]/mb[1])-np.log2(ma[2]/ma[1]))
    return R
import shutil,concurrent.futures as F
def one(a):
    j,n,ed,V,mats,out,tex,frames=a[:8]; D=S+f'probev/{os.getpid()}_{j}/'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D); shutil.copytree(W+'shaders',D+'shaders')
    for x in ('assets','data'):
        if os.path.exists(W+x): os.symlink(W+x,D+x)
    for f,o,r in ed: t=open(D+'shaders/'+f).read(); assert o in t,(n,o); open(D+'shaders/'+f,'w').write(t.replace(o,r))
    import subprocess; sp=getattr(subprocess,'_P0',subprocess.Popen); subprocess._P0=sp; subprocess.Popen=lambda *q,**k: sp(*q,**dict(k,cwd=D))
    e=v.Engine(D+'o',tex=tex,frames=frames); A=[]; pics=[]
    for q,film,c,l in V: w=e.shot('s',c,l); pics.append(np.hstack([film,w.rgb])); A.append(bins(film,w,mats,c) if len(a)>8 else stat(film,w,mats))
    e.close(); shutil.rmtree(D)
    if out: cv2.imwrite(f'{out}_{n}.jpg',np.vstack(pics))
    return n,A
EB=[1,4,7,11,16,24,60]
def bins(film,w,mats,c):      # per view: light against the walls of the same picture, and red/green, by how steeply one looks down
    m=w.id[...,0].astype(int)-1; a,b=lin(film),lin(w.rgb); ya,yb=a@Y,b@Y; u=m.astype(np.uint8); ok=(ya>.008)&(yb>.008)&(ya<.8)&(yb<.8)&(cv2.erode(u,np.ones((7,7)))==cv2.dilate(u,np.ones((7,7)))); q=np.log2(np.maximum(yb,1e-5)/np.maximum(ya,1e-5)); g=np.log2(np.maximum(b[...,0],1e-5)/np.maximum(b[...,1],1e-5))-np.log2(np.maximum(a[...,0],1e-5)/np.maximum(a[...,1],1e-5)); nz=w.id[...,3]/127.5-1
    wl=ok&np.isin(m,[names.index(x) for x in ('LIMESTONE','BRICK_HALL','BRICK_CHAPEL','BRICK_RED','PALESTONE','ASHLAR')])&(np.abs(nz)<.3)
    if wl.sum()<800: return {}
    H,Wd=m.shape; y,x=np.mgrid[:H,:Wd]; f=H/2/np.tan(np.radians(c[5])/2); d=np.stack([(x-Wd/2)/f,(y-H/2)/f,np.ones_like(x,float)],-1)@v.basis(c[3],c[4],c[6] if len(c)>6 else 0); el=-np.degrees(np.arcsin(d[...,2]/np.linalg.norm(d,axis=-1))); R={}
    for n in mats:
        t=ok&(m==names.index(n))&(nz>.7)
        for j in range(6):
            k=t&(el>=EB[j])&(el<EB[j+1])
            if k.sum()>250: R[n,j]=(np.median(q[k])-np.median(q[wl]),np.median(g[k]))
    return R
def table(vs,variants,mats,out=None,tex=512,frames=4,par=2):
    global stat; V=views(vs); stat=lambda film,w,mats: None
    with F.ProcessPoolExecutor(par,mp_context=__import__('multiprocessing').get_context('fork')) as X:
        for n,A in X.map(one,[(j,n,ed,V,mats,out,tex,frames,1) for j,(n,ed) in enumerate(variants)]):
            print(n)
            for x in mats:
                r=[]
                for j in range(6):
                    for tag in ('t','d'):
                        z=[a[x,j] for a,q in zip(A,V) if (x,j) in a and q[0][0]==tag]; r.append('%+.2f/%+.2f(%d)'%(*np.median(np.array(z),0),len(z)) if z else ' '*14)
                print('   %-12s'%x,' | '.join(r[2*j]+' '+r[2*j+1] for j in range(6)))
            sys.stdout.flush()
def run(vs,variants,mats,out=None,tex=512,frames=4,par=2):
    V=views(vs)
    with F.ProcessPoolExecutor(par,mp_context=__import__('multiprocessing').get_context('fork')) as X:
        for n,A in X.map(one,[(j,n,ed,V,mats,out,tex,frames) for j,(n,ed) in enumerate(variants)]):
            print(n); [print('   %-12s'%x,'  '.join('L%+.2f rg%+.2f bg%+.2f'%z[x] if x in z else ' '*22 for z in A)) for x in mats]; sys.stdout.flush()
