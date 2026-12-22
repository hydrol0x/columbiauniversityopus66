import post as p,numpy as np,sys
# mt.py "name: SEC u v; SEC u v; .." : one lamp from several bearings, with globe height over the ground
def multi(L):
    R=[p.ray(int(s),u,v) for s,u,v in L]; w=np.ones(len(R))
    for _ in range(8):
        A=np.zeros((2,2)); b=np.zeros(2)
        for (q,d),k in zip(R,w): e=d[:2]/np.hypot(*d[:2]); n=np.array([-e[1],e[0]]); A+=k*np.outer(n,n); b+=k*n*(n@q[:2])
        X=np.linalg.solve(A,b); res=[]; H=[]
        for q,d in R: e=d[:2]/np.hypot(*d[:2]); t=(X-q[:2])@e; res.append(np.degrees((X-q[:2])@np.array([-e[1],e[0]])/max(t,1))); H.append(q[2]+d[2]/np.hypot(*d[:2])*t-p.gz(*X))
        D=[np.hypot(*(X-q[:2])) for q,d in R]; w=np.array([1/(max(x,2)**2)/(1+(r/1.5)**2) for x,r in zip(D,res)])
    return X,res,H,D
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,b=a.split(':'); L=[(int(q.split()[0]),float(q.split()[1]),float(q.split()[2])) for q in b.split(';')]; X,r,H,D=multi(L); print(n,np.round(X,1),'deg',np.round(r,1),'h',np.round(H,2),'D',np.round(D,0))
