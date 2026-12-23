import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
P=json.load(open(S+'colour/cams.json')); d=sys.argv[1]; pale=[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE') if m in N]; BN=names()
X=load(d,'tour_*'); reds=[N.index(m) for m in ('BRICK_HALL','BRICK_CHAPEL','BRICK_RED','QUARRY','HERRINGBONE','HEX','DECKBRICK','STEP') if m in N]; import collections
par=dict(F.CAM); 
for lab,p in (('camera as in use',par),('half 3.04 slope 1.09 sat .90',dict(par,slope=1.09,half=3.04,sat=.90)),('sat 1',dict(par,sat=1.))):
    O=obs(X,p,mn=10,zmax=80); print(lab)
    for m in reds:
        out=[]
        for a,b in ((0,300),(300,700),(700,1020),(1020,1500),(1500,2100)):
            q=[]
            for s in np.unique(O[(O[:,0]>=a)&(O[:,0]<b),0]):
                g=O[:,0]==s; pl=O[g&np.isin(O[:,1],pale)]; r=O[g&(O[:,1]==m)]
                if not len(pl) or not len(r) or pl[:,4].sum()<60: continue
                e=np.average(pl[:,5:8],axis=0,weights=pl[:,4]); q.append((*(np.average(r[:,5:8],axis=0,weights=r[:,4])-e),*np.average(r[:,8:11],axis=0,weights=r[:,4])))
            if len(q)<3: out.append('      -       '); continue
            q=np.array(q); c=np.exp(np.median(q[:,:3],0))*np.median(q[:,3:],0); out.append('g%.2f b%.2f n%-3d'%(c[1]/c[0],c[2]/c[1],len(q)))
        print('  %-13s'%N[m],' | '.join(out))
