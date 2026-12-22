import os; os.environ['OMP_NUM_THREADS']='2'
from view import *; from inv import frame
import sys
from scipy.optimize import least_squares
W_='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6941bf3fdf92151/'
px,lt=sky2(W_+'assets/bake/sky_overcast.pak'); px=cv2.resize(px.astype(np.float32),(2048,512),interpolation=cv2.INTER_AREA)
LU=np.array([.2126,.7152,.0722])
P0=np.log(np.array([.030,.24,.50, .085,.16,.30, .075,.50,.70, 1.1,1.1]))
def late(c,t,p):
    q=np.exp(p); w=ss(.15,.85,c[...,0]/np.maximum(c[...,2],1e-3))[...,None]; l=(c@LU/2.7)[...,None]
    L=q[:3]*(l*2.1)**q[9]*(1-w)+w*(q[3:6]+(q[6:9]-q[3:6])*ss(.45,1.35,l))*l**q[10]
    return np.exp(np.log(np.maximum(c,1e-4))*(1-t)+np.log(np.maximum(L,1e-4))*t)
def load(s,out='after',p=P0):
    cam=K[str(s)]; im=cv2.resize(cv2.imread(S+f'sky/{out}/{s:04d}.jpg'),(640,360),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(float); z=np.load(S+f'full/{s:04d}.npz')['z']
    b=open(S+f'sky/{out}/{s:04d}.msr','rb').read(); w,h=struct.unpack('<ii',b[:8]); dd=np.frombuffer(b[-w*h*4:],'<f4').reshape(h,w); sk=cv2.resize((dd<=0).astype(np.uint8) if (dd<=0).mean()>.01 else (dd>5e3).astype(np.uint8),(640,360),interpolation=cv2.INTER_AREA)
    if sk[0].mean()<sk[-1].mean(): sk=sk[::-1]
    m=cv2.erode(sk,np.ones((7,7)))>0; d,uv=dirs(cam); t=day(s); c=lookup(px,d)[m]; cl=late(c,t,p); best=min((np.abs(post(cl[::17],2.**e,'overcast',uv[m][::17])-im[m][::17]).mean(),e) for e in np.arange(-3,6,.05))
    fi,fm=frame(s); fm&=(z==0); return dict(s=s,t=t,c=c,uv=uv[m],ev=best[1],err=best[0],film=fi[fm],our=im[m])
F=[1060,1136,1168,1240,1306,1780,1800,1862,1894,2188,2198,2248,2264]
def qs(a): 
    o=np.argsort(a@LU); n=len(a); return np.array([a[o[int(n*i/8):int(n*(i+1)/8)]].mean(0) for i in range(8)])
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'after'; D=[load(s,out) for s in F]
    for d in D: d['fq']=qs(d['film']); k=max(1,len(d['c'])//1500); d['cs']=d['c'][::k]; d['us']=d['uv'][::k]; print(d['s'],'t%.2f ev %.2f err %.1f'%(d['t'],d['ev'],d['err']),'film',d['film'].mean(0).round().astype(int),'ours',d['our'].mean(0).round().astype(int))
    def f(p):
        r=[]
        for d in D: r.append((qs(post(late(d['cs'],d['t'],p),2.**d['ev'],'overcast',d['us']))-d['fq']).ravel()/8)
        return np.concatenate(r+[(p-P0)*1.5])
    s=least_squares(f,P0,method='trf',loss='soft_l1'); q=np.exp(s.x).round(3); print('blue',q[:3],'dark',q[3:6],'bright',q[6:9],'pow',q[9:],'cost',s.cost,(f(P0)**2).sum()/2)
    for d in D: a=post(late(d['cs'],d['t'],s.x),2.**d['ev'],'overcast',d['us']); print(d['s'],'film',d['fq'][[0,4,7]].round().astype(int).tolist(),'new',qs(a)[[0,4,7]].round().astype(int).tolist())
