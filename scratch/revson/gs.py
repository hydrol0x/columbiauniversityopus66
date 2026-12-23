import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/revson')
import gz, numpy as np
g=gz.ground(); print(type(g))
g0=g[0] if isinstance(g,tuple) else g
for k,v in g0.items():
    v=np.array(v).reshape(-1,3,3)
    c=v.mean(1); m=(c[:,0]>95)&(c[:,0]<262)&(c[:,1]>-100)&(c[:,1]<85)
    if m.sum():
        q=v[m]; z=q[...,2]; print(k,m.sum(),'x',q[...,0].min().round(1),q[...,0].max().round(1),'y',q[...,1].min().round(1),q[...,1].max().round(1),'z',np.percentile(z,[0,10,50,90,100]).round(2))
