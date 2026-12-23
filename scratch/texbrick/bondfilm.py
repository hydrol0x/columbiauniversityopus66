"""course height and bond of brick in the film: rectifies flat patches (true metres) and looks for the peaks in their spectrum"""
import sys,os,re,glob,json,math,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.environ['REPO']; sys.path.insert(0,R+'/tools'); import video_match as v
FULL=os.environ.get('FULL',S+'full/'); names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(R+'/src/world.h').read()),re.S).group(1).split(','):
    n=t.strip().split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
want=[names.index('M_'+m) for m in sys.argv[1].split(',')]; MAX=float(sys.argv[2]) if len(sys.argv)>2 else .030
K={int(s):p for s,p in json.load(open(os.environ.get('POSES',S+'poses_pool.json'))).items()}; H,W=360,640; yy,xx=np.mgrid[0:H,0:W]; res=[]
for f in sorted(glob.glob(FULL+'[0-9]*.npz')):
    s=int(os.path.basename(f)[:-4])
    if s not in K: continue
    n=np.load(f); ids=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; z=n['z']/50.; m=np.isin(ids,want)&(z>0)
    if m.sum()<900: continue
    P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),z.ravel().astype(float),K[s]).reshape(H,W,3); im=None; got=0
    for w in (120,80,56):
        ok=cv2.boxFilter(m.astype(np.float32),-1,(w,w),normalize=True)
        for cy in range(w//2,H-w//2,w//2):
            for cx in range(w//2,W-w//2,w//2):
                if ok[cy,cx]<.95: continue
                q=P[cy-w//2:cy+w//2:4,cx-w//2:cx+w//2:4].reshape(-1,3); mm=m[cy-w//2:cy+w//2:4,cx-w//2:cx+w//2:4].ravel(); q=q[mm]; c=q.mean(0); u,sv,vt=np.linalg.svd(q-c,full_matrices=False); nr=vt[2]
                if sv[2]/math.sqrt(len(q))>.03 or abs(nr[2])>.3: continue
                d=np.array(K[s][:3])-c; dist=np.linalg.norm(d); cs=abs(nr@d)/dist; mpp=dist/v.focal(K[s][5])
                if cs<.4 or mpp/cs**.5>MAX: continue
                if im is None: im=cv2.imread(FULL+(f'{s:04d}.png' if os.path.exists(FULL+f'{s:04d}.png') else f'{s}.png'))
                nr=nr if nr@d>0 else -nr; side=mpp*w*.95; r=.008; n0=int(side/r); up=np.array([0,0,1.]); up=up-nr*(up@nr); up/=np.linalg.norm(up); rt=np.cross(up,nr); g=(np.arange(n0)+.5-n0/2)*r; G=c+g[None,:,None]*rt-g[:,None,None]*up; uv=v.project(G.reshape(-1,3),K[s]); uv=uv[0] if isinstance(uv,tuple) else uv; mp=(uv.reshape(n0,n0,2)-.5).astype(np.float32); o=[]
                for a in (im[:,:640],im[:,640:]):
                    p=cv2.remap(a,mp[...,0],mp[...,1],cv2.INTER_CUBIC); g_=np.log(cv2.cvtColor(p,cv2.COLOR_BGR2GRAY).astype(float)+4); g_-=cv2.GaussianBlur(g_,(0,0),14); W2=np.outer(np.hanning(n0),np.hanning(n0)); N=1024; F=np.abs(np.fft.fft2(g_*W2,(N,N)))**2; fy=np.fft.fftfreq(N,r)[:,None]; fx=np.fft.fftfreq(N,r)[None]
                    A=(np.abs(fx)<1.0)&(fy>1/.092)&(fy<1/.05); k=np.unravel_index(np.argmax(np.where(A,F,0)),F.shape); co=1/fy[k[0],0]; sn=F[k]/np.median(F[(np.abs(fx)<1.0)&(fy>1/.092)&(fy<1/.05)])
                    B=(np.abs(np.abs(fy)-.5/co)<.12/co)&(np.abs(fx)>1/.40)&(np.abs(fx)<1/.075); k2=np.unravel_index(np.argmax(np.where(B,F,0)),F.shape); o+= [co*1000,sn,1000/abs(fx[0,k2[1]]),F[k2]/np.median(F[B])]
                res.append((s,mpp*1000,cs,*c,*o)); got+=1
        if got: break
print('  sec mm/px  cos |  place  |  film: course mm (strength), half-course peak: wavelength mm (strength) | ours same')
for t in res:
    if t[7]>30: print(f'{t[0]:5d} {t[1]:4.0f} {t[2]:.2f} | {t[3]:.0f},{t[4]:.0f},{t[5]:.0f} | {t[6]:.1f} ({t[7]:.0f}) {t[8]:.0f} ({t[9]:.0f}) | {t[10]:.1f} ({t[11]:.0f}) {t[12]:.0f} ({t[13]:.0f})')
