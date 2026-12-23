# film/ours by viewing angle: a sheen that is not in the film shows as a ratio falling (and turning yellow) towards flat angles
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import glob
d=sys.argv[1]; p=dict(F.CAM); cams={}
for f in glob.glob(d+'/tour*.npz'): q=np.load(f); cams[int(q['sec'])]=q['cam'][:3]
X=load(d,'tour*'); C=np.array([cams[s] for s in X['s']]); V=C-X['x']; V/=np.linalg.norm(V,axis=1)[:,None]; nv=np.abs((V*X['n']).sum(1)); c=invert(X['u'],p); o=(X['h']+X['g'])*shade_factor(X,p); L=np.log(np.maximum(c,2e-4)/np.maximum(o,2e-4)); ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)&(X['m']<len(N))&(X['z']<60); up=X['n'][:,2]>.9; wall=np.abs(X['n'][:,2])<.2
E={}
for s in np.unique(X['s']): k=ok&(X['s']==s)&wall&(nv>.5); E[s]=np.median(L[k],0) if k.sum()>200 else np.full(3,np.nan)
e=np.array([E[s] for s in X['s']]); L=L-e; ok&=np.isfinite(e[:,0]); B=[0,.08,.15,.22,.3,.4,.5,.65,.8,1.01]
print('film/ours R G B after taking out the frame (its walls seen squarely), by cosine of viewing angle; blocks'); print(' '*20+'  '.join('%.2f-%.2f         '%(a,b) for a,b in zip(B,B[1:])))
def row(nm,k):
    r=[]
    for a,b in zip(B,B[1:]):
        q=k&(nv>=a)&(nv<b); r.append('%.2f %.2f %.2f %4d'%(*np.exp(np.median(L[q],0)),min(q.sum(),9999)) if q.sum()>60 else ' '*19)
    print('%-18s  '%nm+'  '.join(r))
for day in ((0,1020),(1020,2100)):
    t=ok&(X['s']>=day[0])&(X['s']<day[1]); print('seconds',day); row('ALL GROUND',t&up); row('ALL WALLS',t&wall)
    for m in ('HERRINGBONE','DECKBRICK','PLAZABRICK','HEX','SLAB','STEP','AGGREGATE','ASPHBLOCK','LAWN','LIMESTONE','JURA','PALESTONE','BRICK_HALL','BRICK_CHAPEL','QUARRY'): q=t&(X['m']==N.index(m)); row(m,q&(up if m in ('HERRINGBONE','DECKBRICK','PLAZABRICK','HEX','SLAB','STEP','AGGREGATE','ASPHBLOCK','LAWN') else wall))
