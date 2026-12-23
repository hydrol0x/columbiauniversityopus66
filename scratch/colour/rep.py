# is the film's colour variation in the stone or in the camera?  same half-metre cell of wall in different frames
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import glob
d=sys.argv[1]; p=dict(F.CAM); B=bins(); YX=np.concatenate([np.load(f)['yx'] for f in sorted(glob.glob(d+'/*.npz'))]); X=load(d); X['yx']=YX
def alb(u,X):      # material colour as OKLab, light taken out by our own render's light
    c=invert(u,p)/shade_factor(X,p); L=(X['h']+X['g'])/np.maximum(X['a'],1e-3); return oklab(np.maximum(c/np.maximum(L,1e-4),1e-4))
U,V=alb(X['u'],X),alb(X['r'],X); fc=facing(X['n']); ok=(X['z']<45)&(X['u'].max(1)<235)&(X['m']<len(N)); K=np.stack([X['s'],X['m'],X['b'],fc],1)
u,i=np.unique(K,axis=0,return_inverse=True); i=i.ravel(); 
def cen(Q):
    Q=Q.copy(); o=np.argsort(i,kind='stable'); 
    for g in np.split(o,np.cumsum(np.bincount(i))[:-1]): Q[g]-=np.median(Q[g],0)
    return Q
DU,DV=cen(U),cen(V)
# colour shading of the lens
R=DU-DV; yy,xx=X['yx'].T; print('film - ours by place in the picture (a,b x1000), columns left..right, rows top..bottom')
for r in range(3): print('   '.join('%+5.1f %+5.1f'%tuple(1000*np.median(R[ok&(yy//30==r)&(xx//32==c)][:,1:],0)) for c in range(5)))
# repeatability
cell=np.floor(X['x']/ .5).astype(int); G={}
sel=ok&(np.abs(X['n'][:,2])<.5)
for mat in ('LIMESTONE','JURA','PALESTONE','TERRACOTTA','BRICK_HALL','BRICK_CHAPEL','BRICK_BUFF','HERRINGBONE','HEX','SLAB','GRANITE','LAWN','STEP','DECKBRICK'):
    m=N.index(mat); s=ok&(X['m']==m); q=np.concatenate([X['m'][s][:,None],X['b'][s][:,None],cell[s]],1); uq,j=np.unique(q,axis=0,return_inverse=True); j=j.ravel(); fr=X['s'][s]
    key=j*10000+0; o=np.lexsort((fr,j)); du,dv,fj,ff=DU[s][o],DV[s][o],j[o],fr[o]; 
    # mean per cell and frame
    t=fj*10000+ff; ut,ix,c=np.unique(t,return_index=True,return_counts=True); mu=np.add.reduceat(du,ix)/c[:,None]; mv=np.add.reduceat(dv,ix)/c[:,None]; cj=ut//10000; cf=ut%10000
    same=(cj[1:]==cj[:-1])&(cf[1:]-cf[:-1]>=20)
    if same.sum()<100: print(mat,'few'); continue
    clip=lambda a: np.clip(a,-np.percentile(abs(a),97,0),np.percentile(abs(a),97,0)); mu,mv=clip(mu),clip(mv)
    a,b=mu[:-1][same],mu[1:][same]; e,f=mv[:-1][same],mv[1:][same]; cu,cv=(a*b).mean(0),(e*f).mean(0); 
    print('%-12s pairs %5d | film total sd L a b x1000: %5.1f %5.1f %5.1f, that repeats: %5.1f %5.1f %5.1f | ours total %5.1f %5.1f %5.1f repeats %5.1f %5.1f %5.1f | corr film-ours %.2f %.2f %.2f'%(mat,same.sum(),*1000*np.concatenate([a,b]).std(0),*1000*np.sqrt(np.maximum(cu,0)),*1000*np.concatenate([e,f]).std(0),*1000*np.sqrt(np.maximum(cv,0)),*[np.corrcoef(mu[:,k],mv[:,k])[0,1] for k in range(3)]))
print('\nscale: covariance of the residual at the same moment, by distance on the wall (film | ours), sd x1000 = sqrt(cov); and slope of a,b on L')
from scipy.spatial import cKDTree
rng=np.random.default_rng(0)
for mat in ('LIMESTONE','JURA','PALESTONE','BRICK_HALL','BRICK_CHAPEL','HERRINGBONE','HEX','LAWN','STEP'):
    m=N.index(mat); s=np.nonzero(ok&(X['m']==m)&(X['z']<30))[0]; out=[]; P=X['x'][s].astype(float)+(X['s'][s]*1000.)[:,None]*np.array([1,0,0]); T=cKDTree(P); q=rng.choice(len(s),min(4000,len(s)),replace=False)
    for r0,r1 in ((.15,.3),(.3,.6),(.6,1.2),(1.2,2.5),(2.5,5),(5,10)):
        v=rng.normal(size=(len(q),3)); acc=[]
        for t in range(12):
            v=rng.normal(size=(len(q),3)); v/=np.linalg.norm(v,axis=1)[:,None]; d,j=T.query(P[q]+v*rng.uniform(r0,r1,(len(q),1)),distance_upper_bound=.3*r0+.05); g=np.isfinite(d); acc.append(np.stack([q[g],j[g]],1))
        A=np.concatenate(acc); c=lambda D: np.clip(D[s],-np.percentile(abs(D[s]),97,0),np.percentile(abs(D[s]),97,0)); cu,cv=c(DU),c(DV); out.append((len(A),np.sqrt(np.maximum((cu[A[:,0]]*cu[A[:,1]]).mean(0),0))*1000,np.sqrt(np.maximum((cv[A[:,0]]*cv[A[:,1]]).mean(0),0))*1000))
    sl=lambda D:[np.polyfit(np.clip(D[s,0],-.1,.1),D[s,k],1)[0] for k in (1,2)]
    print('%-12s'%mat,' '.join('%.1f-%.1fm: %.0f/%.1f/%.1f|%.0f/%.1f/%.1f '%(r[0],r[1],*o[1],*o[2]) for r,o in zip(((.15,.3),(.3,.6),(.6,1.2),(1.2,2.5),(2.5,5),(5,10)),out)),' slope film a %+.3f b %+.3f ours a %+.3f b %+.3f'%(*sl(DU),*sl(DV)))
