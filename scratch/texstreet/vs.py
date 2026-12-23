"""vs.py OUT "SEC OLDMAT NEWMAT [OLDTINT NEWTINT]".. : film | old | new ground at the solved camera, only where the frame shows that material; statistics of contrast by size on the ground"""
import os,sys,json,subprocess,numpy as np,cv2,math
S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4c1237d7519643c6'; sys.path.insert(0,W+'/tools'); import video_match as v,re
K=json.load(open(S+'poses_pool.json')); names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(S+'texstreet/old/world.h').read()),re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
O=S+'texstreet/old/'; old=dict(os.environ,WH=O+'world.h',WC=O+'world.cpp',RC=O+'render.cpp',DIR=O+'shaders',TDIR=O+'tex',SIZE='640x360',COLS='1',N='16'); new=dict(os.environ,SIZE='640x360',COLS='1',N='16')
J=[]
for a in sys.argv[2:]:
    q=a.split(); s=q[0]; k=K[s]; n=np.load(S+f'full/{int(s):04d}.npz'); ids=n['id'][...,0].astype(int)-1 if n['id'].ndim==3 else n['id'].astype(int)-1; z=n['z']/50.; m=(ids==names.index('M_'+q[1]))&(z>0); yy,xx=np.mgrid[0:360,0:640]; P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),z.ravel().astype(float),k).reshape(360,640,3); near=m&(z<14); gz=np.median(P[near][:,2]) if near.sum()>200 else np.median(P[m][:,2]); m&=abs(P[...,2]-gz)<.35
    f=2*math.degrees(math.atan(180/v.focal(k[5]))); cam=f"{k[0]} {k[1]} {k[2]-gz:.3f} {k[3]} {k[4]} {f:.2f}"; J.append((s,q,m,z,cam))
def run(env,i):
    a=[]; 
    for s,q,m,z,cam in J: a.append(f"{q[1+i]} {cam}"+(' '+q[3+i] if len(q)>4 else ''))
    subprocess.run(['python3',S+'texstreet/plane.py',S+f'texstreet/_vs{i}.png']+a,env=env,check=True,stdout=subprocess.DEVNULL); im=cv2.imread(S+f'texstreet/_vs{i}.png'); return [im[k*360:(k+1)*360] for k in range(len(J))]
A,B=run(old,0),run(new,1); rows=[]; tab=[]
for k,(s,q,m,z,cam) in enumerate(J):
    F=cv2.imread(S+f'full/{int(s):04d}.png')[:,:640]; E=[]; use=cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0; use[:24,:]=0; use&=~((np.mgrid[0:360,0:640][0]<24))
    mpp=z/v.focal(K[s][5])
    for im in (F,A[k],B[k]):
        g=(im.astype(np.float32)@np.array([.114,.587,.299],np.float32)); g=cv2.GaussianBlur(g,(0,0),1.0 if im is not F else .01); lg=np.log(np.maximum(g,4)); w=m.astype(np.float32); pr=None; c=[]
        for sg in (1.2,2.5,5,10,20,40):
            b=cv2.GaussianBlur(lg*w,(0,0),sg)/np.maximum(cv2.GaussianBlur(w,(0,0),sg),1e-3)
            if pr is not None: d=(pr-b)[use]; c.append(float(np.sqrt(np.mean(np.clip(d,-3*np.median(abs(d))*1.5,3*np.median(abs(d))*1.5)**2))))
            pr=b
        E.append((np.median(im[use],0)[::-1],c))
    r=lambda a,b:' '.join(f'{x/y:.2f}' for x,y in zip(a,b)); print(s,q[1],'->',q[2],'px',int(use.sum()),'film',E[0][0],'old',E[1][0],'new',E[2][0],'| contrast old/film',r(E[1][1],E[0][1]),'| new/film',r(E[2][1],E[0][1])); 
    gray=lambda im:np.where(m[...,None],im,(im*.0+45).astype(np.uint8)); t=[gray(x).copy() for x in (F,A[k],B[k])]
    for i in (1,2): g=np.median(F[use],0)/np.median(t[i][use],0); t[i]=np.where(m[...,None],np.clip(t[i]*g,0,255),t[i]).astype(np.uint8)
    t[0]=F.copy(); cv2.putText(t[0],s,(5,20),0,.6,(0,255,255),2); rows.append(np.hstack(t))
cv2.imwrite(sys.argv[1],np.vstack(rows),[1,93])
