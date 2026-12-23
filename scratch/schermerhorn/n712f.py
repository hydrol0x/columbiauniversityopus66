import re
src=open('n712.py').read().split('c=solve2')[0]; exec(src)
def F_(fov): 
    return v.focal(fov)
import numpy as np
def S(pri_z=None,fovs=(50,53,55.5,58,61),yfix=None):
    for fov in fovs:
        global F
        import vw; vw.F=v.focal(fov)
        def f(q):
            c=[*q[:5],fov,q[5]]; r=[]
            for (u,w),ax,pl,co,val in cons:
                o,d=vw.ray(c,u,w); i='xyz'.index(ax); t=(pl-o[i])/d[i]; j='xyz'.index(co); r.append(np.clip((o[j]+d[j]*t-val)*12,-200,200) if t>0 else 200)
            if pri_z: r.append((q[2]-pri_z)*20)
            if yfix: r.append((q[1]-yfix)*20)
            return np.array(r)
        best=None
        for i in ([47.2,117,47.9,-70,0,0],[45,122,48.5,-68,-3,0]):
            r=least_squares(f,i,x_scale=[1,1,.3,3,3,3],loss='soft_l1',f_scale=2)
            if best is None or r.cost<best.cost: best=r
        print(fov,pri_z,yfix,best.x.round(2).tolist(),'cost',round(best.cost,1),'max',abs(f(best.x)[:len(cons)]).max().round(1))
S(); S(47.95); S(47.95,yfix=117.3)
g=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); 
for (x,y) in ((45.4,115),(45.4,117),(45.4,122.7),(47.5,118),(39,118),(39,122)): m=np.hypot(g[:,0]-x,g[:,1]-y)<1.2; print(x,y,m.sum(),np.median(g[m,2]) if m.any() else None)
