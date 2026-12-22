# strength of the mirror in real panes: film turned back to linear light, over the radiance the pane mirrors (render with F = 1, rooms black)
import sys,glob,os,numpy as np,cv2; sys.path.insert(0,'tools'); import light_fit as F, video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/texglass/'; N=F.materials(); GL=N.index('GLASS'); REF=[N.index(k) for k in N if k.startswith('BRICK') or k in('LIMESTONE','GRANITE','CITYWALL')]
def inv(bgr,frame,p=F.CAM):       # film colour -> linear light, by Newton steps on light_fit.shade
    return None
def curve(evening,lum):           # table per channel ignoring the gamut mix: enough for near-grey window colours
    x=np.exp(np.linspace(np.log(1e-4),np.log(60),1500)); X=dict(h=np.repeat(x[:,None],3,1),g=np.zeros((1500,3)),s=np.full(1500,2000 if evening else 0),lum=np.full(1500,lum),r2=np.zeros(1500)); return x,F.shade(X,F.CAM)[:,::-1]
def load(d,s): return dict(np.load(S+d+'/%04d.npz'%s))
def rows(d='g_n',lo=0,hi=9999):
    R=[]
    for f in sorted(glob.glob(S+'g_m/*.npz')):
        s=int(os.path.basename(f)[:4])
        if not lo<=s<hi: continue
        m,n=load('g_m',s),load(d,s); i=n['id'][...,0].astype(int)-1
        if (i==GL).sum()<150: continue
        c='/tmp/claude-0/s/948675706019/scratchpad/texglass/g_n/al_%04d.npz'%s
        if os.path.exists(c): q=np.load(c); film,seen=q['f'],q['s']
        else: film,seen=F.align(n['film'],n['rgb']); np.savez_compressed(c,f=film,s=seen)
        x,cu=curve(s>=F.NIGHT,float(n['lum'])); L=np.stack([np.interp(film[...,2-k].astype(float),cu[:,k],x) for k in range(3)],-1)
        gl=F.glare(n['hdr'].astype(np.float32)); gl=cv2.resize(gl.astype(np.float32),(640,360)); yy,xx=np.mgrid[0:360,0:640]; vg=np.maximum(1-F.CAM['vig']*((((xx+.5)/640-.5)*640/360*.8)**2+((yy+.5)/360-.5)**2),.3)[...,None]; L=np.maximum(L/vg-gl,1e-4)
        e=cv2.morphologyEx(i.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0; ok=~e&(seen>.4)&(n['z']>0)&(n['z']<110)&(film.max(-1)<250)
        w=np.isin(i,REF)&ok
        k=np.median(np.log(L[w]+1e-3)-np.log(n['hdr'][w].astype(float)+1e-3)) if w.sum()>500 else 0.
        # directions
        B=v.basis(*n['cam'][3:5],n['cam'][6]) if len(n['cam'])>6 else v.basis(n['cam'][3],n['cam'][4],0); fo=180/np.tan(np.radians(n['cam'][5])/2); D=np.stack([(xx+.5-320)/fo,(yy+.5-180)/fo,np.ones_like(xx,float)],-1)@B; P=n['cam'][:3]+D*n['z'][...,None]; D/=np.linalg.norm(D,axis=-1,keepdims=True)
        no=np.cross(np.roll(P,-1,1)-np.roll(P,1,1),np.roll(P,-1,0)-np.roll(P,1,0)); no/=np.linalg.norm(no,axis=-1,keepdims=True)+1e-9; nv=np.abs((no*D).sum(-1)); up=np.abs(no[...,2])
        sky=(i<0)&(n['z']==0); sl=np.median(n['hdr'][sky],0) if sky.sum()>500 else np.full(3,np.nan)
        g=(i==GL)&ok&(up<.15)
        if g.sum()<60: continue
        o=np.zeros((g.sum(),22)); o[:,0]=s; o[:,1]=nv[g]; o[:,2:5]=L[g]; o[:,5:8]=m['hdr'][g]; o[:,8:11]=n['hdr'][g]; o[:,11:14]=n['emit'][g]; o[:,14:17]=n['alb'][g]; o[:,17]=k; o[:,18:21]=sl; o[:,21]=n['z'][g]; R.append(o)
    return np.concatenate(R)
if __name__=='__main__':
    R=rows(); np.save(S+'mir.npy',R); print(R.shape,len(np.unique(R[:,0])))
