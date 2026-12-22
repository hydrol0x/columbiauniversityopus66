# colour factors of the frames in DIR, exposure of each frame taken from all other materials as fitted over the old set
import numpy as np,cv2,sys,re
S='/tmp/claude-0/s/948675706019/scratchpad/'; names=[n for n in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0587d1262d757e37/src/world.h').read(),re.S).group(1)) if n!='M_LAYERS']; M=np.load(S+'texstone/M.npy',allow_pickle=True).item(); lin=lambda c:(c/255.)**2.2
mine=('M_JURA','M_LIMESTONE','M_TERRACOTTA','M_CONCRETE','M_MARBLE'); D=sys.argv[1]
for s in sys.argv[2:]:
    s=int(s); i=cv2.imread(f'{D}/{s:04d}.png'); n=np.load(f'{D}/{s:04d}.npz'); d=n['id']; ids=(d[...,0] if d.ndim==3 else d).astype(int)-1; z=n['z']/50.; e=cv2.morphologyEx(ids.astype('f4'),cv2.MORPH_GRADIENT,np.ones((5,5)))>0; u,r=[lin(cv2.GaussianBlur(x,(0,0),1.5).astype(float))[...,::-1] for x in (i[:,:640],i[:,640:])]; q={}
    for m in np.unique(ids):
        k=(ids==m)&~e&(z>0)&(z<70)
        if k.sum()>700 and 0<=m<len(names): q[names[m]]=(np.log(np.median(u[k],0)+1e-4)-np.log(np.median(r[k],0)+1e-4),k.sum())
    o=[(v[0]-M.get(k,0),np.sqrt(v[1])) for k,v in q.items() if k not in ('M_JURA','M_MARBLE') and k in M]
    F=np.array([np.array(sorted((a[c],w) for a,w in o))[lambda t:np.searchsorted(np.cumsum(t[:,1]),t[:,1].sum()/2),0][0] if False else np.median(np.repeat([a[c] for a,w in o],[max(1,int(w/8)) for a,w in o])) for c in range(3)])
    print(s,'exposure',np.exp(F).round(2),{k:np.exp(q[k][0]-F).round(2).tolist() for k in mine if k in q})
