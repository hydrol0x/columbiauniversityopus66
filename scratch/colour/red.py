# red.py: hue of the red materials against the pale ones, film by film. ratio film/ours of G/R and B/R after the frame's light is taken from pale stone only
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
P=json.load(open(S+'colour/cams.json')); d=sys.argv[1]; pale=[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE','TERRACOTTA') if m in N]; reds=('BRICK_HALL','BRICK_CHAPEL','QUARRY','HERRINGBONE','PLAZABRICK','DECKBRICK','REDPAINT')
for f in ('tour','drone1','drone2','feb21','kid'):
    X=load(d,f+'_*')
    if f!='tour': X['lum'][:]=0; X['s']=X['s']%5000; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=0)
    else: p=dict(F.CAM)
    O=obs(X,p,mn=10,zmax=150)
    for nm in reds:
        if nm not in N: continue
        T=[]
        for s in np.unique(O[:,0]):
            g=O[:,0]==s; a=O[g&np.isin(O[:,1],pale)]; b=O[g&(O[:,1]==N.index(nm))]
            if not len(a) or not len(b): continue
            e=np.average(a[:,5:8],axis=0,weights=a[:,4]); T.append((*(np.average(b[:,5:8],axis=0,weights=b[:,4])-e),b[:,4].sum(),*np.average(b[:,8:11],axis=0,weights=b[:,4])))
        if len(T)>2: T=np.array(T); q=np.array([wmed(T[:,j],T[:,3]**.5) for j in range(3)]); al=np.median(T[:,4:7],0); print('%-7s %-13s frames %3d  film/ours R %.2f G %.2f B %.2f   G/R x %.2f  B/G x %.2f   our albedo %.3f %.3f %.3f (B/G %.2f)'%(f,nm,len(T),*np.exp(q),np.exp(q[1]-q[0]),np.exp(q[2]-q[1]),*al,al[2]/al[1]))
