exec(open('ba.py').read().split("x=np.concatenate([[Q0")[0])
KC=['D','t','d']; n0=len(KC)
def unpack(x): return x[:n0],x[n0:].reshape(len(N),9)
def resid(x,out=False):
    q0,Cv=unpack(x); R=[]
    for n,c in zip(N,Cv):
        q=dict(zip(KC,q0),L=c[7],s=c[8],H=Q0['H']); f,k1,ff,p,_=V[n]; A=np.array([P(k,q) for k in p]); X=(A-c[3:6])@Ro.from_rotvec(c[:3]).as_matrix().T; xy=X[:,:2]/np.maximum(X[:,2:],.1); r2=(xy**2).sum(1,keepdims=True); uv=xy*(1+k1*r2)*f*c[6]+[1920,1080]; e=uv-np.array(list(p.values())); R.append(e if out else np.concatenate([e.ravel()/2,[(c[6]-1)*(5 if ff else 400)]]))
    return R if out else np.concatenate(R)
x=np.concatenate([[Q0[k] for k in KC]]+[np.concatenate([cam0(n),[2.1,1.33]]) for n in N]); r=least_squares(resid,x,loss='soft_l1',max_nfev=3000); q,C=unpack(r.x)
print(dict(zip(KC,q.round(3))))
for n,e,c in zip(N,resid(r.x,True),C): print(n,'L %.3f s %.3f'%(c[7],c[8]),'cam',c[3:6].round(2),'f x%.3f'%c[6],'rms',np.sqrt((e**2).mean()).round(1),{k:float(w) for k,w in zip(V[n][3],np.abs(e).max(1).round(1))})
for n,e in zip(N,resid(r.x,True)): print(n,{k:tuple(int(t) for t in w) for k,w in zip(V[n][3],e.round())})
