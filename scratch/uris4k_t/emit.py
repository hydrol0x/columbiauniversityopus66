import sys; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/fr.py').read())
x=np.load(D+'f_31.npy'); c,U,W,d,k,tw,L=frames(x,257); N=24
t=np.linspace(0,L,N+1); ks=CubicSpline(np.linspace(0,L,M),k,bc_type='natural')(t); ts=np.interp(t,np.linspace(0,L,5),tw); K=np.round(np.c_[ks,ts],3)
p,dd,u=c[0].round(3),d[0],U[0]; h=L/96
P=[p]; w=np.cross(u,dd); a_,b_=dd.copy(),u.copy()
for i in range(96):
    s=(i+.5)/96*N; j=min(int(s),N-1); f=s-j; q=K[j]*(1-f)+K[j+1]*f; om=np.cross(a_,b_)*q[0]+np.cross(a_,np.cross(b_,a_))*q[1]+a_*q[2]; r2=rot(nz(om),np.linalg.norm(om)*h/2); p=p+(r2@a_)*h; a_=r2@r2@a_; b_=r2@r2@b_; b_=nz(b_-a_*(a_@b_)); P.append(p)
print('end',p.round(3),c[-1].round(3),'dir',a_.round(3),d[-1].round(3),'u',b_.round(3),U[-1].round(3))
f=lambda v:', '.join(('%.3f'%z).rstrip('0').rstrip('.').replace('-0.','-.').lstrip('0') if abs(z)>=.0005 else '0' for z in v)
g=lambda v:'{'+', '.join((lambda s:(s if '.' in s else s+'.')+'f' if s not in('0','') else '0')(q) for q in f(v).split(', '))+'}'
print('p',g(c[0]),'d',g(d[0]),'u',g(U[0]),'L',round(L,3)); print(', '.join(g(r) for r in K))
P0=np.array([3.536,52.197,48.111]); A0=nz(np.array([-.727,.523,-.444])); B0=np.array([.627,.769,-.12]); B0=nz(B0-A0*(A0@B0)); Lr=round(L,3); NS=96
def run(K):
    p=P0.copy(); a_,b_=A0,B0; P=[p]; Us=[b_]; h=Lr/NS
    for i in range(NS):
        s=(i+.5)/NS*N; j=min(int(s),N-1); f_=s-j; q=K[j]*(1-f_)+K[j+1]*f_; om=np.cross(a_,b_)*q[0]+np.cross(a_,np.cross(b_,a_))*q[1]+a_*q[2]; n_=np.linalg.norm(om); r2=rot(om/n_,n_*h/2); p=p+(r2@a_)*h; a_=r2@r2@a_; b_=r2@r2@b_; P.append(p); Us.append(b_)
    return np.array(P),np.array(Us)
ii=np.linspace(0,256,NS+1).round().astype(int); K0=K.copy()
r=least_squares(lambda y:np.r_[(run(y.reshape(-1,3))[0]-c[ii]).ravel(),.5*(run(y.reshape(-1,3))[1]-U[ii]).ravel(),.02*(y-K0.ravel())],K0.ravel(),max_nfev=8,diff_step=1e-4)
K=r.x.reshape(-1,3).round(3); P,Us=run(K); print('max dev',np.abs(P-c[ii]).max(),np.abs(Us-U[ii]).max()); print(', '.join(g(r) for r in K))
