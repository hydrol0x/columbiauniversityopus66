# fits another film's camera (curve, saturation, one light per frame and facing) against our scene with the tour's material corrections
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
from scipy.optimize import least_squares
def tourC(dt):
    O=obs(load(dt,'tour*'),dict(F.CAM)); ms,C,cs,E,R,mi,ci=solve(O,O[:,[0,3]]); n=np.bincount(mi,O[:,4]); f=np.array([len(np.unique(O[mi==k,0])) for k in range(len(ms))]); return {m:c for m,c,q,g in zip(ms,C,n,f) if q>300 and g>=3},O,(ms,C,E,cs,R,mi,ci)
def group(X,mn=12,zmax=400):
    ok=(X['u'].max(1)<236)&(X['u'].min(1)>4)&(X['z']<zmax)&(X['m']<len(N)); fc=facing(X['n']); K=np.stack([X['s'],X['m'],X['b'],fc],1)[ok]; u,i,n=np.unique(K,axis=0,return_inverse=True,return_counts=True); i=i.ravel(); o=np.argsort(i,kind='stable'); idx=np.nonzero(ok)[0]; R=[]
    for k,q in zip(u,np.split(o,np.cumsum(n)[:-1])):
        if len(q)<mn: continue
        j=idx[q]; R.append((*k,len(q),*np.median(X['u'][j],0),*np.median(X['h'][j]+X['g'][j],0),*np.median(X['a'][j],0),np.median(X['z'][j]),np.median(X['r2'][j])))
    return np.array(R)
def fitcam(G,C,verbose=True):
    mk=G[:,1]*1e8+G[:,2]; Cc=np.array([C.get(m,np.full(3,np.nan)) for m in mk]); k=np.isfinite(Cc[:,0]); G,Cc=G[k],Cc[k]; cu,ci=np.unique(G[:,[0,3]],axis=0,return_inverse=True); ci=ci.ravel(); w=np.minimum(G[:,4],300)**.25; H=np.log(np.maximum(G[:,8:11],1e-5)); grp=[np.nonzero(ci==q)[0] for q in range(len(cu))]; grp=[g for g in grp if len(g)>1]
    def res(x):
        p=dict(slope=x[0],half=x[1],shoulder=3.5e-4,sat=x[2]); L=np.log(np.maximum(invert(G[:,5:8],p),2e-4))-H-Cc; r=[]
        for g in grp: r.append(((L[g]-np.array([wmed(L[g,j],w[g]) for j in range(3)]))*w[g][:,None]).ravel())
        return np.concatenate(r)
    b=None
    for s0 in ((1.0,1.45,.9),(1.3,1.2,1.1)):
        r=least_squares(res,s0,bounds=([.5,.2,.3],[2.5,6,2.5]),diff_step=.02,loss='soft_l1',f_scale=.3)
        if b is None or r.cost<b.cost: b=r
    if verbose: print('  slope %.2f half %.2f sat %.2f  cost %.1f  groups %d  rms %.3f'%(*b.x,b.cost,len(grp),np.sqrt((b.fun**2).mean())))
    return dict(slope=b.x[0],half=b.x[1],shoulder=3.5e-4,sat=b.x[2])
if __name__=='__main__':
    dt,do=sys.argv[1:3]; C,OT,_=tourC(dt); print(len(C),'materials known from the tour')
    print('tour itself (should give back 1.02 1.45 .82):'); fitcam(group(load(dt,'tour*')),C); P={}
    for f in ('drone1','drone2','feb21','kid'): print(f); P[f]=fitcam(group(load(do,f+'*')),C)
    json.dump(P,open(S+'colour/cams.json','w'))
