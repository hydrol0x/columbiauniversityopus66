# camred.py DIR: colour of every (material, building) as each film saw it, light taken from the pale stone and our own light, i.e. albedo by film; then the matrix from the other films to the tour
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from an import *
P=json.load(open(S+'colour/cams.json')); d=sys.argv[1]; pale=[N.index(m) for m in ('LIMESTONE','JURA','PALESTONE') if m in N]; T={}; FL=('tour','drone1','drone2','feb21','kid'); BN=names()
for f in FL:
    X=load(d,f+'_*')
    if f!='tour': X['lum'][:]=0; X['s']=X['s']%5000; p=dict(P[f],ed=0,ee=0,dr=1,db=1,er=1,eb=1,vig=0)
    else: p=dict(F.CAM)
    O=obs(X,p,mn=10,zmax=150); Q={}
    for s in np.unique(O[:,0]):
        g=O[:,0]==s; a=O[g&np.isin(O[:,1],pale)]
        if a[:,4].sum()<60 if len(a) else True: continue
        e=np.average(a[:,5:8],axis=0,weights=a[:,4])
        for r in O[g&~np.isin(O[:,3],[9])]: Q.setdefault((int(r[1]),int(r[2]) if N[int(r[1])] not in('HERRINGBONE','LAWN') else 0),[]).append((*(r[5:8]-e),r[4],*r[8:11]))
    for k,v in Q.items():
        v=np.array(v)
        if len(v)>=3 and v[:,3].sum()>150: c=np.array([wmed(v[:,j],v[:,3]**.5) for j in range(3)]); T.setdefault(k,{})[f]=(np.exp(c)*np.median(v[:,4:7],0),len(v))
rows=[]; print('albedo by film (light from the pale stone of the same frame): R G B, and b = B/G, g = G/R')
for k,v in sorted(T.items()):
    if 'tour' not in v or len(v)<2: continue
    o=np.array([v[f][0] for f in v if f!='tour']); m=np.exp(np.median(np.log(o),0)); t=v['tour'][0]; rows.append((k,t,m,len(o),min(v['tour'][1],20)))
    print('%-13s %-22s tour %.3f %.3f %.3f (g %.2f b %.2f)  others %.3f %.3f %.3f (g %.2f b %.2f) %s'%(N[k[0]],BN.get(k[1],'-')[:22] if k[1] else '-',*t,t[1]/t[0],t[2]/t[1],*m,m[1]/m[0],m[2]/m[1],' '.join('%s:g%.2f,b%.2f'%(f[0]+f[-1],v[f][0][1]/v[f][0][0],v[f][0][2]/v[f][0][1]) for f in v if f!='tour')))
import pickle; pickle.dump(rows,open(S+'colour/camred.pkl','wb'))
