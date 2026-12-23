# reds.py DIR [MINFILMS]: every red material: colour and spread (OKLab) of what stood there against ours, light from the greys of the same frame. Hue from all films, the tour listed apart
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
BN=names(); P=json.load(open(S+'colour/cams.json')); D=[S+'colour/g/'+d for d in sys.argv[1].split(',')]; R={}
GR=[N.index(m) for m in ('LIMESTONE','PALESTONE','JURA','STEP','GRANITE','AGGREGATE','HEX','TERRACOTTA','SLAB','KERB')]
for f in ('tour','drone1','drone2','feb21','kid'):
    X=[load(d,f+'_*') for d in D if glob.glob(d+'/'+f+'_*')]
    if not X: continue
    X={k:np.concatenate([x[k] for x in X]) for k in X[0]} if len(X)>1 else X[0]
    if f!='tour': X['lum'][:]=0; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=.0)
    else: p=dict(F.CAM)
    c=invert(X['u'],p); fa=shade_factor(X,p); ours=(X['h']+X['g'])*fa; ok=(X['u'].max(1)<238)&(X['u'].min(1)>3)&(X['z']<(260 if f[:2]=='dr' else 80)); al=X['a']
    for s in np.unique(X['s']):
        k=ok&(X['s']==s); gr=k&np.isin(X['m'],GR)&(al[:,1]/al[:,0]>.78)&(al[:,1]/al[:,0]<1.06)
        if gr.sum()<120: continue
        E=np.exp(np.median(np.log(np.maximum(c[gr],1e-4)/np.maximum(ours[gr],1e-4)),0)); red=k&(al[:,1]/np.maximum(al[:,0],1e-4)<.74)
        for key in {(int(a),int(b)) for a,b in zip(X['m'][red],X['b'][red])}:
            q=red&(X['m']==key[0])&(X['b']==key[1])
            if q.sum()<40: continue
            est=c[q]*al[q]/np.maximum(ours[q],1e-5)/E; a,b=oklab(np.maximum(est,1e-4)),oklab(al[q]); R.setdefault(key,{}).setdefault(f,[]).append(np.r_[np.median(a,0),np.median(b,0),np.median(est,0),np.median(al[q],0),np.percentile(a[:,0],90)-np.percentile(a[:,0],10),np.percentile(b[:,0],90)-np.percentile(b[:,0],10),np.std(np.hypot(a[:,1],a[:,2])),np.std(np.hypot(b[:,1],b[:,2])),q.sum()])
W=dict(tour=1.,drone1=.8,drone2=1.,feb21=1.,kid=.6)
def ch(v): return np.hypot(v[1],v[2]),np.degrees(np.arctan2(v[2],v[1]))
print('%-12s %-20s | film L  C   h  | ours L  C   h  | tour C h | G/R film ours, B/R film ours | spread L film ours, C film ours | films'%('material','building'))
rows=[]
for key,v in R.items():
    o=[f for f in v if f!='tour' and len(v[f])>=2]
    n=sum(len(x) for x in v.values()); m={f:np.median(v[f],0) for f in v}; U=o or list(v)
    if n<4: continue
    w=np.array([W[f]*len(v[f])**.5 for f in U]); a=np.average([m[f] for f in U],axis=0,weights=w); rows.append((-n,key,a,m.get('tour'),{f:len(v[f]) for f in v},bool(o)))
for n,key,a,t,fr,o in sorted(rows,key=lambda r:r[0]):
    cf,hf=ch(a[:3]); co,ho=ch(a[3:6]); T='%.3f %3.0f'%ch(t[:3]) if t is not None else '   -    '
    print('%s%-12s %-20s | %.2f %.3f %3.0f | %.2f %.3f %3.0f | %s | %.2f %.2f  %.2f %.2f | %.3f %.3f  %.3f %.3f | %s'%(' ' if o else '*',N[key[0]],(BN.get(key[1],'-') if key[1] else '-')[-20:],a[0],cf,hf,a[3],co,ho,T,a[7]/a[6],a[10]/a[9],a[8]/a[6],a[11]/a[9],a[12],a[13],a[14],a[15],' '.join(f[0]+f[-1]+str(k) for f,k in fr.items())))
