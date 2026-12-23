import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
P=json.load(open(S+'colour/cams.json')); d=sys.argv[1]; want=sys.argv[2].split(','); pale=[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE') if m in N]
for f in ('tour','drone1','drone2','feb21','kid'):
    X=load(d,f+'_*')
    if f!='tour': X['lum'][:]=0; X['s']=X['s']%5000; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=0)
    else: p=dict(F.CAM)
    O=obs(X,p,keyb=False,mn=4,zmax=150)
    for w in want:
        if w not in N: continue
        T=[]
        for s in np.unique(O[:,0]):
            g=O[:,0]==s; a=O[g&np.isin(O[:,1],pale)]; b=O[g&(O[:,1]==N.index(w))]
            if not len(a) or not len(b): continue
            e=np.average(a[:,5:8],axis=0,weights=a[:,4]); T.append((*(np.average(b[:,5:8],axis=0,weights=b[:,4])-e),b[:,4].sum(),*np.average(b[:,8:11],axis=0,weights=b[:,4]),s))
        if T: T=np.array(T); q=np.array([wmed(T[:,j],T[:,3]**.5) for j in range(3)]); al=np.median(T[:,4:7],0); y=al*np.exp(q); sd=np.std(T[:,:3],0) if len(T)>2 else np.full(3,np.nan); print('%-7s %-12s frames %3d blocks %5d x %.2f %.2f %.2f (scatter %.2f)  ours %.3f %.3f %.3f  film %.3f %.3f %.3f'%(f,w,len(T),T[:,3].sum(),*np.exp(q),sd.mean(),*al,*y))
