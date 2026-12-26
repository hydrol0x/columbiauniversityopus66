from t_fit import *
for n in ('t03','t05'):
    a=photo(n); q=see.points(a); o=solve(q[0],a.shape[1::-1],sig=.004); r=np.abs(o.res[:,:2]).max(1)*1000; i=np.argsort(-r)[:14]; print(n,[(int(k),round(float(r[k]),1)) for k in i])
z=np.load(L+'w/corr.npz'); print(z['sp'][i]*1); m=lm(); 
C=m.v0; mir=np.load(L+'w/mp_mirror.npy'); d=np.linalg.norm(C-C[mir]*[-1,1,1],axis=1)*1000; print('unmirrored',[(int(k),d[k].round(1)) for k in np.argsort(-d)[:10]]); mp=np.load(L+'w/mp_can.npy'); 
X=np.c_[mp,np.ones(468)]; B=np.linalg.lstsq(X,C[:468],rcond=None)[0]; e=np.linalg.norm(X@B-C[:468],axis=1)*1000; print('off affine',[(int(k),e[k].round(1)) for k in np.argsort(-e)[:12]])
