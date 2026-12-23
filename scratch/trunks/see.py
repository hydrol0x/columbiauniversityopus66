# see.py x y ...: views where the index holds points within .9 m of the trunk
import numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; z=np.load(S+'index.npz')
import json
a=[float(q) for q in sys.argv[1:]]
for x,y in zip(a[::2],a[1::2]):
    r=[]
    for f in ['tour','oct23','feb21','kid','drone1','drone2','alumni']:
        if f+'_s' not in z: continue
        P=json.load(open(S+f+'.poses.json')); ss,X=z[f+'_s'],z[f+'_x']
        for i,s in enumerate(ss):
            c=P.get(str(s)); 
            if c is None: continue
            d=np.hypot(X[i,...,0]-x,X[i,...,1]-y); m=d<.8
            n=int(m.sum())
            if n: v,u=np.nonzero(m); r.append((n,f,int(s),round(float(np.hypot(c[0]-x,c[1]-y)),1),int(u.mean()*24+12),int(v.mean()*24+12),int(v.max()*24)))
    r.sort(reverse=True); print(x,y); [print('  ',q) for q in r[:9]]
