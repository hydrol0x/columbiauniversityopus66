import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import pickle; R=pickle.load(open(S+'colour/camred.pkl','rb')); W=[r for r in R if N[r[0][0]] in('BRICK_HALL','BRICK_CHAPEL','BRICK_RED','QUARRY','BRICK_BUFF')]; BN=names()
t=np.array([r[1] for r in W]); o=np.array([r[2] for r in W]); sr=.255/.224
def f(k): G=o[:,1]+k*(o[:,1]*sr-o[:,0]); return np.stack([o[:,0],G,o[:,2]],1)
for k in (0,.06,.12,.18,.24,.3): c=f(k); print('k %.2f  log g: camera/tour median %+.3f  log b %+.3f   scatter %.3f %.3f'%(k,*[np.median(np.log(a)) for a in ((c[:,1]/c[:,0])/(t[:,1]/t[:,0]),(c[:,2]/c[:,1])/(t[:,2]/t[:,1]))],*[np.std(np.log(a)) for a in ((c[:,1]/c[:,0])/(t[:,1]/t[:,0]),(c[:,2]/c[:,1])/(t[:,2]/t[:,1]))]))
for r,a,b in zip(W,t,o): print('%-12s %-24s need g x %.2f  b/r x %.2f  frames %d films %d'%(N[r[0][0]],BN.get(r[0][1],'-')[:24],(b[1]/b[0])/(a[1]/a[0]),(b[2]/b[0])/(a[2]/a[0]),r[4],r[3]))
# where pale stone stands after the camera's white balance, in our own pictures
X=load(S+'colour/g/t2','tour_*'); p=dict(F.CAM); c=(X['h']+X['g'])*shade_factor(X,p); ps=np.isin(X['m'],[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE')]); br=np.isin(X['m'],[N.index(m) for m in ('BRICK_HALL',)]); u=invert(X['u'],p); ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)
for l,e in (('day',X['s']<1020),('evening',X['s']>=1020)):
    for nm,q in (('ours',c),('film',u)): a=np.median(q[e&ps&ok]/q[e&ps&ok][:,1:2],0); b=np.median(q[e&br&ok]/q[e&br&ok][:,1:2],0); print(l,nm,'pale stone R/G %.3f B/G %.3f   hall brick R/G %.3f B/G %.3f'%(a[0],a[2],b[0],b[2]))
