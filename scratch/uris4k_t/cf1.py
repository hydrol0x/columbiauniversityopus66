exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/cf.py').read())
K=np.array([[3.71,52.33,48.18],[2.67,53.13,47.59],[1.93,53.40,47.07],[1.15,53.37,47.08],[.52,53.20,47.62],[.25,53.07,48.28],[0,53.31,48.92],[-.19,54.05,49.52],[-.84,54.68,49.37],[-1.45,55.05,48.25],[-1.65,54.30,47.09],[-1.45,53.10,47.14],[-1.80,52.25,47.98],[-2.39,51.80,48.49],[-2.98,51.35,49.0]])
cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; T=np.linspace(0,cs[-1],40); KK=np.stack([np.interp(T,cs,K[:,i]) for i in range(3)],-1)
def f0(x):
    S,h=chain(x); P=np.array([s[0] for s in S]); c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; Q=np.stack([np.interp(np.linspace(0,c[-1],40),c,P[:,i]) for i in range(3)],-1); return float(((Q-KK)**2).sum(1).mean())+.01*sum(max(0,.63-abs(x[9+4*k])) for k in range(NA))
d=K[1]-K[0]; az=np.arctan2(d[1],d[0]); el=np.arctan2(d[2],np.hypot(d[0],d[1])); B=(9,None)
for sd in range(6):
    rg=np.random.default_rng(sd); x0=[*K[0],az,el,0,.62]+[.8,1.2,.9,rg.uniform(-3,3),.3,3.,1.0,rg.uniform(-3,3),.3,1.5,.9,rg.uniform(-3,3),1.2]; r=cma(f0,x0,[.3,.3,.3,.3,.3,.8,.001]+[.4,.6,.2,1.5]*3+[.4],500,pop=24,seed=sd,tm=14); print(sd,r[0]); B=min(B,r,key=lambda t:t[0])
np.save(D+'x0.npy',B[1]); print(B[1].round(2)); print(np.round(cost(B[1],True),2))
