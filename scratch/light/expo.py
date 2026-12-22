exec(open('/tmp/claude-0/s/948675706019/scratchpad/light/fit4.py').read())
from scipy.optimize import brentq
a_,b_,SAT,V_=.835,1.45,.85,.58
def pipe(c,sat=SAT): v=np.maximum(c@M,1e-7)/.18; y=v**a_; v=y*(1+1e-4*y**3)/(y+b_); l=(v@Lw)[:,None]; return np.clip((l+(v-l)*sat)@I,0,1.05)
f=D['f0'][:,None]; c0=(np.maximum(D['nf'],1e-5)*(1-f)+D['fc']*f)*(1-V_*D['r2'])[:,None]
z=np.load(S+'f5.npz'); C=z['C']; LV={int(os.path.basename(p)[:4]):p for p in glob.glob(S+'d0/*.npz')}
Q=[]
for i,s in enumerate(fs):
    k=fi==i; e=np.zeros(3)
    for _ in range(12):
        L=np.log(np.maximum(D['y'][k],.012)/np.maximum(pipe(c0[k]*np.exp(e+C[ci[k]]*.5)),.012)); e+=np.median(L,0)*1.2
    d=load(LV[s]); h=(d['hdr'].astype(float)@Lw); y_,x_=np.mgrid[0:360,0:640]; u,v=(x_+.5)/640,1-(y_+.5)/360; g=np.exp(-((u-.5)**2+(v-.42)**2)*3)      # as in lum.frag
    wm=lambda t,w:(t*w).sum()/w.sum(); lh=np.log2(np.clip(h,1e-4,60)); m=[wm(lh,g),wm(lh,g*0+1),np.log2(wm(np.minimum(h,4),g)),np.log2(wm(np.minimum(h,4),g*0+1)),wm(np.log2(np.clip(h,1e-4,.6)),g),(d['z']<=0).mean(),wm(np.minimum(h,3.)**.5,g*0+1),np.median(lh),wm(lh,np.exp(-((u-.5)**2+(v-.5)**2)*12)),wm(lh,(v<.5)*1.),np.log2(np.median(d['hdr'][d['z']<=0]@Lw)) if (d['z']<=0).sum()>2000 else np.nan]
    Q.append([s,*(e/np.log(2)),*m]); 
Q=np.array(Q); np.save(S+'expo.npy',Q); y=Q[:,2]; print('needed log2 gain: day mean %.2f sd %.2f, evening %.2f sd %.2f'%(y[Q[:,0]<1020].mean(),y[Q[:,0]<1020].std(),y[Q[:,0]>1020].mean(),y[Q[:,0]>1020].std()))
nm=['logmean centre','logmean all','linmean centre','linmean all','logmean clip.6','skyfrac','sqrtmean','median','logspot','loglower','skylum']
for grp in ((0,1020),(1020,2020),(0,2020)):
    k=(Q[:,0]>=grp[0])&(Q[:,0]<grp[1]); print(grp,'n',k.sum())
    for j,n in enumerate(nm[:-1]):
        x=Q[k,4+j]; A=np.c_[np.ones(k.sum()),x]; s,_,_,_=np.linalg.lstsq(A,y[k],rcond=None); print('  %-16s gain = %.2f %+.2f*x  resid sd %.2f   (with slope -1: sd %.2f)'%(n,*s,(y[k]-A@s).std(),(y[k]+x).std()))
    A=np.c_[np.ones(k.sum()),Q[k,4],Q[k,9]]; s=np.linalg.lstsq(A,y[k],rcond=None)[0]; print('  centre log + skyfrac',np.round(s,2),'sd %.2f'%(y[k]-A@s).std())
print('time: sec gain(EV) r/g b/g'); print(' | '.join('%d %.2f %.2f %.2f'%(q[0],q[2],2**(q[1]-q[2]),2**(q[3]-q[2])) for q in Q))
