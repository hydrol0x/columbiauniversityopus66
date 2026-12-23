# joint fit: tree positions and girths from trunk edges in several frames, cameras allowed to move a little
from tk import *
from scipy.optimize import least_squares
def run(obs,sp=.5,sy=.4,sb=1.5,verbose=True,guess={}):
    names=sorted(obs); fr=sorted({s for o in obs.values() for s,*_ in o}); fi={s:i for i,s in enumerate(fr)}; x0=[]
    for n in names:
        L=obs[n]; f=[foot(s,*q) for s,*q in L if len(q)>2 and q[2]]; f=[a for a in f if a]; g=guess.get(n) or (np.median([a[0] for a in f]),np.median([a[1] for a in f]),np.median([a[2] for a in f])); x0+=[g[0],g[1],np.log(g[2])]
    x0=np.array(x0+[0]*(3*len(fr)),float); T=3*len(names)
    def res(x,full=False):
        r=[]; info=[]
        for i,n in enumerate(names):
            X,Y,lw=x[3*i:3*i+3]
            for s,*q in obs[n]:
                cam=P[str(s)]; dx,dy,da=x[T+3*fi[s]:T+3*fi[s]+3]; f=v.focal(cam[5]); d=np.array([X-cam[0]-dx,Y-cam[1]-dy]); a=np.arctan2(d[1],d[0])-np.radians(cam[3]+da); D=np.hypot(*d); z=D*np.cos(a); u=320-f*np.tan(a); w=np.exp(lw)*f/max(z,.5); uc=(q[0]+q[1])/2; rb=(u-uc)/sb/2; rw=np.log(w/(q[1]-q[0]))/.15; rf=0
                if len(q)>2 and q[2]:
                    F=foot(s,*q); rf=0 if F is None else np.log(D/np.hypot(F[0]-cam[0],F[1]-cam[1]))/.15
                r+=[rb,rw,rf*.6]; info.append((n,s,round(u-uc,1),round(float(w/(q[1]-q[0])),2),round(float(np.exp(rf*.15)),2)))
        for s in fr: dx,dy,da=x[T+3*fi[s]:T+3*fi[s]+3]; r+=[dx/sp,dy/sp,da/sy]
        return info if full else np.array(r,float)
    o=least_squares(res,x0,loss='soft_l1',f_scale=2.,max_nfev=25); x=o.x
    if verbose:
        for q in res(x,True): print('  %-5s %5s  du %6.1f  width x%.2f  dist x%.2f'%q)
        for s in fr: print('  cam',s,np.round(x[T+3*fi[s]:T+3*fi[s]+3],2))
    out={n:(round(x[3*i],2),round(x[3*i+1],2),round(float(np.exp(x[3*i+2])),2)) for i,n in enumerate(names)}
    for n in names: print(n,out[n],len(obs[n]))
    return out
