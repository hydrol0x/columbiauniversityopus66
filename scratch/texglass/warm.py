import numpy as np,sys,struct
S='/tmp/claude-0/s/948675706019/scratchpad/texglass/'; W=np.load(S+'byb_%s.npy'%sys.argv[1]); sys.argv=['x','none']
import re
src=open(S+'byb.py').read().split("D=sys.argv")[0]; exec(src)
names=[x[1] or str(x[0]) for x in B]
Y=np.array([.2126,.7152,.0722])
for lo,hi in ((0,1020),(1020,1480),(1480,2020)):
    q=W[(W[:,0]>=lo)&(W[:,0]<hi)]; print('== seconds',lo,hi)
    f,o=q[:,10:13],q[:,13:16]
    def warm(a): return (a[:,0]>1.15*a[:,2])&(a@Y>.05)
    wf,wo=warm(f),warm(o); T=[]
    for b_ in np.unique(q[:,1]):
        j=q[:,1]==b_
        if j.sum()<500: continue
        T.append((j.sum(),names[int(b_)] if b_>=0 else '-',int(B[int(b_)][0]) if b_>=0 else 0,len(np.unique(q[j,0])),wf[j].mean(),wo[j].mean(),np.median(f[j&wf]@Y) if (j&wf).sum()>30 else np.nan,np.median(o[j&wo]@Y) if (j&wo).sum()>30 else np.nan,(np.median(f[j&wf],0)/np.median(f[j&wf]@Y)).round(2) if (j&wf).sum()>30 else '',(np.median(o[j&wo],0)/np.median(o[j&wo]@Y)).round(2) if (j&wo).sum()>30 else ''))
    print('  all: warm film %.3f ours %.3f'%(wf.mean(),wo.mean()))
    for t in sorted(T,key=lambda t:-t[0])[:16]: print('  %-26s %d px %6d fr %2d warm share film %.2f ours %.2f | brightness %.3f %.3f | tint film %s ours %s'%(t[1][:26],t[2],t[0],t[3],*t[4:]))
