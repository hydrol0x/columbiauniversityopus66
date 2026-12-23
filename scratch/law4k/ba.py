# bundle: K known points, all others free; O[view][name]=(u,v[,w])
from cal import *
K=dict(PNW=(168.87,-30.77,81.23),PNE=(184.26,-30.76,81.23),PSW=(168.83,-74.02,81.23),PSE=(184.2,-74.02,81.23),TNE=(191.36,-24.65,75.47),TSW=(161.88,-80.19,75.47),TSE=(191.3,-80.19,75.47),TNW=(161.93,-24.64,75.47),VSW=(148.7,-89.63,53.69),
 LSW=(165.71,-83.15,55.38),LNW=(165.71,-80.15,55.38),MSW=(182.17,-87.43,55.41),MSE=(184.05,-87.43,55.41),MNW=(182.17,-83.99,55.41),BSW=(191.31,-73.97,56.71),BSE=(208.71,-73.97,56.71),GSE=(183.97,-83.99,68.67),GSW=(169.04,-83.99,68.67))
exec(open('obs.py').read())
def run(views,verbose=True,fovfree=True):
    names=sorted({n for v in views for n in O[v] if n not in K}); C0=[INIT.get(v) or cam(v) for v in views]
    X0=[]
    x=np.concatenate([np.array(C0,float).ravel(), np.array([G.get(n,(165,-70,54)) for n in names],float).ravel()]) if names else np.array(C0,float).ravel(); nc=len(views)*7
    def res(x,out=False):
        r=[]; tab={}
        P=dict(K); P.update({n:x[nc+3*i:nc+3*i+3] for i,n in enumerate(names)})
        for i,v in enumerate(views):
            c=x[7*i:7*i+7]; f=v.split(':')[0]; l=LENS[f]; ns=list(O[v]); u,z=proj([P[n] for n in ns],c,l[1],l[2]); 
            for j,n in enumerate(ns):
                o=O[v][n]; w=o[2] if len(o)>2 else 1; e=(u[j]-o[:2]); tab[v,n]=e; e=e*w if z[j]>.3 else np.array([1e3,1e3]); r+=list(e)
            r+=[(c[5]-(l[0] or 55))/ (.15 if l[0] else 20)*3, c[6]*.5]
        for n in names:
            if n in G: r+=list((P[n]-np.array(G[n]))*.3)
        return (r,tab,P) if out else np.array(r)
    b=least_squares(res,x,loss='soft_l1',f_scale=4,x_scale='jac',max_nfev=400); r,tab,P=res(b.x,True)
    for i,v in enumerate(views):
        c=b.x[7*i:7*i+7]; save(v.split(':')[0],v.split(':')[1],c)
        if verbose: print(v,np.round(c,2),'\n   ',' '.join(f'{n}:{tab[v,n][0]:.0f},{tab[v,n][1]:.0f}' for n in O[v]))
    for n in names: print(n,np.round(P[n],2),len([1 for v in views if n in O[v]]))
    return P
if __name__=='__main__': run(sys.argv[1:] or list(O))
