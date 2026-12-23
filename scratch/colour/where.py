# where.py DIR MAT[:building] ...: where the blocks of a material lie (2 m cells), with film over ours there (light from the greys)
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
import collections
BN=names(); P=json.load(open(S+'colour/cams.json')); d=S+'colour/g/'+sys.argv[1]; Q=[(q.split(':')+[''])[:2] for q in sys.argv[2:]]; R={tuple(q):collections.defaultdict(list) for q in Q}
GR=[N.index(m) for m in ('LIMESTONE','PALESTONE','JURA','STEP','GRANITE','AGGREGATE','HEX','TERRACOTTA','SLAB','KERB')]
for f in ('tour','drone1','drone2','feb21','kid'):
    X=load(d,f+'_*'); p=dict(F.CAM) if f=='tour' else dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=.0)
    if f!='tour': X['lum'][:]=0
    c=invert(X['u'],p); fa=shade_factor(X,p); ours=(X['h']+X['g'])*fa; ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)&(X['z']<(260 if f[:2]=='dr' else 80)); al=X['a']
    for s in np.unique(X['s']):
        k=ok&(X['s']==s); gr=k&np.isin(X['m'],GR)
        if gr.sum()<120: continue
        E=np.exp(np.median(np.log(np.maximum(c[gr],1e-4)/np.maximum(ours[gr],1e-4)),0))
        for q in Q:
            for i in np.where(k&(X['m']==N.index(q[0])))[0]:
                b=int(X['b'][i]); n=BN.get(b,'-') if b else '-'
                if q[1] and q[1] not in n: continue
                x=X['x'][i]; R[tuple(q)][(round(x[0]/6)*6,round(x[1]/6)*6,round(x[2]/3)*3)].append((f,s,*(c[i]/E/np.maximum(ours[i],1e-5)),*al[i]))
for q,v in R.items():
    print('==',*q)
    for k,l in sorted(v.items(),key=lambda t:-len(t[1]))[:14]:
        a=np.array([r[2:] for r in l]); print('  at %4d %4d z %3d  n %4d frames %3d  x %s  ours %s  %s'%(*k,len(l),len({r[:2] for r in l}),np.median(a[:,:3],0).round(2),np.median(a[:,3:],0).round(3),' '.join('%s%d'%(f,len({r[1] for r in l if r[0]==f})) for f in ('tour','drone1','drone2','feb21','kid') if any(r[0]==f for r in l)),),sorted({int(r[1]) for r in l if r[0]=='tour'})[:6])
