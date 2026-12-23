import sys,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=[S,S+'texbrick']; import film as F, rect; v=F.v
import re; B=eval('dict('+re.search(r'^B=dict\((.*)\)$',open(S+'texbrick/pick.py').read(),re.M).group(1)+')')
import warnings; warnings.filterwarnings('ignore')
D=np.load(S+'texbrick/ix/ids.npz'); ids=dict(zip(D['s'].tolist(),D['id'])); P=rect.P; F.lens('tour'); F.size(3840,2160); BR=[0,1,2,3,70,71]
want=[]
for nm,b in B.items():
    try: bx=F.box(b)
    except SystemExit: continue
    rows=[]
    for i,s in enumerate(rect.ss):
        s=int(s)
        if s not in ids or str(s) not in P or s>2010: continue
        x=rect.X[i]; m=np.isin(ids[s][...,0],BR)&(np.abs(ids[s][...,3].astype(int)-128)<30); k=(x[...,0]>bx[0])&(x[...,0]<bx[2])&(x[...,1]>bx[1])&(x[...,1]<bx[3]); m=cv2.erode((m&k).astype(np.uint8),np.ones((3,3)),borderValue=0)
        if m.sum()<1: continue
        c=P[str(s)]; r=np.linalg.norm(x-np.array(c[:3]),axis=2); n=ids[s][...,1:].astype(float)/127.5-1; cs=np.abs((n*(np.array(c[:3])-x)).sum(2))/r; q=np.where((m>0)&(cs>.35),v.focal(c[5])/r*cs,0)
        for _ in range(3):
            j=np.unravel_index(q.argmax(),q.shape)
            if q[j]<60: break
            rows.append((float(q[j]),s,int(j[1])*24+12,int(j[0])*24+12)); q[max(0,j[0]-9):j[0]+10,max(0,j[1]-9):j[1]+10]=0
    rows.sort(reverse=True); print(nm,len(rows),rows[:3],flush=True); want+=[(nm,)+r for r in rows[:14]]
want.sort(key=lambda r:r[2]); out={}
for nm,q,s,U,V in want:
    try: a,px,p,n=rect.rect(s,U,V,.6,1.5,.8)
    except Exception: continue
    if a.mean()<4 or (a.sum(2)==0).mean()>.02: continue
    L=((a/255.)**2.2)@np.array([.07,.72,.21]); W=L.shape[1]//3; best=0
    pr=np.mean([(lambda t:t/ cv2.GaussianBlur(t[:,None],(1,121),30)[:,0]-1)(L[:,k*W:(k+1)*W].mean(1)) for k in range(3)],0); per=np.arange(32,75); ac=[np.corrcoef(pr[:-t],pr[t:])[0,1] for t in per]; t=int(np.argmax(ac)); best=ac[t]*pr.std()
    out.setdefault(nm,[]).append((round(float(best),4),int(per[t])*1.5,round(px),s,U,V,round(float(ac[t]),2)))
for nm in out: out[nm].sort(reverse=True); print(nm,out[nm][:6])
json.dump(out,open(S+'texbrick/f4/best.json','w'))
