# many feasible chains (end pose and middle of the ring given), ranked by the pictures
import sys,os; sd=int(sys.argv[1]); tm=float(sys.argv[2]); os.environ['DG']='0'
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sf.py').read())
from scipy.optimize import least_squares
_a,_e=np.radians(208),np.radians(28); AX=np.array([np.cos(_e)*np.cos(_a),np.cos(_e)*np.sin(_a),np.sin(_e)]); Cn=np.array([-1.517,53.007,48.665]); rg=np.random.default_rng(sd)
def ends(x,NA):
    p=np.array(x[:3]); az,el,ro,h=x[3:7]; d=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); u=nz(np.cross(d,[0,0,1])); w=np.cross(u,d); R=rot(d,ro); u,w=R@u,R@w; cs=[]; ax_=[]
    for k in range(NA):
        L,th,r,ph=x[7+4*k:11+4*k]; p=p+d*L; n=np.cos(ph)*u+np.sin(ph)*w; ax=np.cross(d,n); c=p+n*r*(1 if th>=0 else -1); R=rot(ax,th if th>=0 else th); p=c+R@(p-c); d,u,w=R@d,R@u,R@w; cs.append(c); ax_.append(ax)
    return p+d*x[7+4*NA],d,u,w,cs,ax_
def feas(x0,NA,ring):
    pr_=x0.copy(); lo=np.array([.3,.15,.15]*0+[ .0,.2,.85,-20]*NA+[.2]); hi=np.array([3.5,5.6,2.6,20]*NA+[3.5]); lo[4*ring+2]=1.; hi[4*ring+2]=1.3
    def res(y):
        x=np.r_[X0,y]; p,d,u,w,cs,axs=ends(x,NA); a=roll_err((u,w),Wc); return np.r_[(axs[ring]-AX)/.15,np.cos(2*x[7+4*ring+3])/.35,(p-W0)/.1,(d-dW)/.1,a/.1,(cs[ring]-Cn)/.12,(y-pr_)/np.tile([1.5,1.2,.6,1.2],NA).tolist()[0:4*NA]+[1.5] if False else np.r_[(y[:-1]-pr_[:-1])/np.tile([1.5,1.5,.6,2.],NA),(y[-1]-pr_[-1])/1.5]]
    s=least_squares(res,np.clip(x0,lo+1e-3,hi-1e-3),bounds=(lo,hi),max_nfev=40); r=res(s.x)[:14]; return s.x,float((r**2).sum())
t0=time.time(); B=[]; EE=[]
while time.time()-t0<tm*.45:
    y=np.concatenate([[rg.uniform(0,2),rg.uniform(.8,2.6),rg.uniform(.9,2),rg.uniform(-np.pi,np.pi)],[rg.uniform(0,.8),rg.uniform(1.5,5.4),rg.uniform(1,1.3),rg.uniform(-np.pi,np.pi)],[rg.uniform(0,.8),rg.uniform(.6,2.6),rg.uniform(.9,2),rg.uniform(-np.pi,np.pi)],[rg.uniform(.4,2)]]); y,e=feas(y,3,1)
    EE.append(e)
    if e>40: continue
    x=np.r_[X0,y]; B.append((cost2(x),e,tuple(x)))
B.sort(key=lambda t:t[0]); print(len(B),len(EE),np.round(sorted(EE)[:5],1),[round(b[0],3) for b in B[:12]],flush=True)
for b in B[:5]: print(np.round(b[2][7:],2).tolist(),flush=True)
s0=np.array([.05,.05,.05,.05,.05,.05,.005]+[.3,.3,.12,.25]*3+[.3])*.6; best=None
for k,b in enumerate(B[:3]):
    r=cma(cost2,np.array(b[2]),s0,5000,pop=16,seed=sd,tm=tm*.18); print('run',k,r[0],flush=True)
    if best is None or r[0]<best[0]: best=r; np.save(D+f's_{sd}.npy',r[1])
print(sd,best[0],cost2(best[1],True)); print(best[1].round(3).tolist())
