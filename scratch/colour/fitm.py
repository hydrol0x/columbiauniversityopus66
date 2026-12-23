import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import pickle; from scipy.optimize import least_squares
R=pickle.load(open(S+'colour/camred.pkl','rb')); skip=('GLASS','PLASTIC','BURLAP','ASPHALT','BRONZE','BRICK_MIXED'); R=[r for r in R if N[r[0][0]] not in skip]
t=np.array([r[1] for r in R]); o=np.array([r[2] for r in R]); w=np.array([min(r[4],20)*min(r[3],3) for r in R])**.5; w/=w.mean()
nm=[N[r[0][0]] for r in R]
def mat(q): M=np.zeros((3,3)); M[0,1],M[0,2],M[1,0],M[1,2],M[2,0],M[2,1]=q[:6]; M[np.arange(3),np.arange(3)]=1-M.sum(1); return M
def res(q,sel=slice(None)):      # chroma only: brightness of each material left free
    y=np.log(np.maximum(o[sel]@mat(q).T,1e-4)); d=y-np.log(t[sel]); d-=d.mean(1,keepdims=True); return (d*w[sel][:,None]).ravel()
for lab,sel in (('all',np.ones(len(R),bool)),('red only',np.array(['BRICK' in n for n in nm])),('without red',np.array(['BRICK' not in n and 'QUARRY' not in n for n in nm]))):
    q=least_squares(lambda q:res(q,sel),np.zeros(6),loss='soft_l1',f_scale=.05).x; r0=res(np.zeros(6),sel).reshape(-1,3); r1=res(q,sel).reshape(-1,3); print(lab,sel.sum(),'median colour error before %.3f after %.3f'%(np.median(np.abs(r0)),np.median(np.abs(r1)))); print(mat(q).round(3))
    if lab=='all': MA=mat(q)
for n in ('BRICK_HALL','HERRINGBONE','BRICK_CHAPEL','QUARRY','DECKBRICK','LAWN','COPPER','HEX','LIMESTONE','STEP'):
    k=[i for i in range(len(nm)) if nm[i]==n]
    if k: a=np.median(o[k],0); b=np.median(t[k],0); c=MA@a; print('%-13s true %s -> camera %s   tour %s'%(n,a.round(3),c.round(3),b.round(3)))
print('--- two numbers: green loses a share of what red has more, blue gains a share')
def ab(q,o): R,G,B=o.T; return np.stack([R,(1+q[0])*G-q[0]*R,B+q[1]*(R-G)],1)
st=np.array([[.255,.224,.186]])
def rs(q,s): y=np.log(np.maximum(ab(q,o[s])/ab(q,st)*st,1e-4)); d=y-np.log(t[s]); d-=d.mean(1,keepdims=True); return (d*w[s][:,None])
wallred=np.array([n in('BRICK_HALL','BRICK_CHAPEL','BRICK_RED','QUARRY','BRICK_BUFF') for n in nm]); grn=np.array([n in('COPPER','LAWN','SASH','PAINT') for n in nm]); ston=np.array([n in('LIMESTONE','JURA','PALESTONE','TERRACOTTA') for n in nm])
q=least_squares(lambda q:rs(q,wallred).ravel(),[0,0],loss='soft_l1',f_scale=.05).x; print('fitted on wall brick only: green share %.2f blue share %.2f'%tuple(q))
for l,s in (('wall brick',wallred),('green things',grn),('pale stone',ston)): print('  %-13s n %2d  error before %.3f after %.3f'%(l,s.sum(),np.median(np.abs(rs([0,0],s)/w[s][:,None])),np.median(np.abs(rs(q,s)/w[s][:,None]))))
k=wallred; print('wall brick: median g tour %.2f others %.2f, b tour %.2f others %.2f, n %d, same sign g %d b %d'%(np.median(t[k,1]/t[k,0]),np.median(o[k,1]/o[k,0]),np.median(t[k,2]/t[k,1]),np.median(o[k,2]/o[k,1]),k.sum(),(t[k,1]/t[k,0]<o[k,1]/o[k,0]).sum(),(t[k,2]/t[k,1]>o[k,2]/o[k,1]).sum()))
