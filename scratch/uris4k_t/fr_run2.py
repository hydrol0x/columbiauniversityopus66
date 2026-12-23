import sys; sd=int(sys.argv[1]); tm=float(sys.argv[2]); st=sys.argv[3]; sg=float(sys.argv[4])
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/fr.py').read())
x0=np.load(D+st); n=len(x0)
def geo(x): c,U,W,d,k,tw,L=frames(x); return np.r_[c.ravel()/np.sqrt(len(c)),(.5*U).ravel()/np.sqrt(len(c)),k.ravel()*.02,tw*.5]
g0=geo(x0); J=np.stack([(geo(x0+1e-4*np.eye(n)[i])-g0)/1e-4 for i in range(n)],1); e,Vv=np.linalg.eigh(J.T@J); P=Vv@np.diag(1/np.sqrt(e+1e-4))@Vv.T
f=lambda y: cost2(x0+P@y)
print('start',f(np.zeros(n)),flush=True)
r=cma(f,np.zeros(n),np.full(n,sg),5000,pop=18,seed=sd,tm=tm); x=x0+P@r[1]
if r[0]<f(np.zeros(n)): np.save(D+f'f_{sd}.npy',x)
print(sd,r[0],cost2(x,True)); print(x.round(3).tolist())
