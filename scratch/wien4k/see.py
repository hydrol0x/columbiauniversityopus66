import sys,numpy as np,json
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
v=F.v
z=np.load(F.REF+'index.npz'); print(z.files)
B={'wien':[220,-91.5,264,-28,41.5],'pres':[263.5,-91.5,284,-65,41.5],'fac':[262,-66,285,-27,41.5]}
for n,b in B.items():
    rows=[]
    for f in F.FILMS:
        if f+'_s' not in z: continue
        ss,X=z[f+'_s'],z[f+'_x']; P=F.poses(f); F.lens(f); F.size(3840,2160)
        for i,s in enumerate(ss):
            c=P.get(str(s))
            if c is None: continue
            k=(X[i,...,0]>b[0])&(X[i,...,0]<b[2])&(X[i,...,1]>b[1])&(X[i,...,1]<b[3])&(X[i,...,2]>b[4])
            if k.sum()<12: continue
            r=np.median(np.linalg.norm(X[i][k]-np.array(c[:3]),axis=1)); y,x=np.nonzero(k); rows.append((k.sum(),f,int(s),v.focal(c[5])/r,r,x.min()*24,x.max()*24,y.min()*24,y.max()*24,[round(q) for q in c[:5]]))
    rows.sort(key=lambda t:-t[0]*1); print(n,len(rows))
    for r in rows[:45]: print(' ',r[0],f'{r[1]}:{r[2]}',f'{r[3]:.0f}px/m {r[4]:.0f}m',r[5:9],r[9])
