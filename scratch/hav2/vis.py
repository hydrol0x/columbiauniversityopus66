import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
z=np.load(F.REF+'index.npz'); print([k for k in z.files if k.endswith('_s')])
def boxpts(x0,y0,x1,y1,z0,z1): return np.array([[x,y,q] for x in (x0,x1) for y in (y0,y1) for q in (z0,z1)],float)
B={'hav':boxpts(-118,74,-54,99,48,73),'wing':boxpts(-77,99,-54,123,48,68),'chan':boxpts(-118,100,-77,160,40,75)}
for f in ('drone1','drone2','kid','feb21','oct23'):
    P=F.poses(f); F.lens(f); F.size(3840,2160)
    for s,c in P.items():
        out=[]
        for n,q in B.items():
            uv,d=v.project(q,c); 
            if (d<1).any(): continue
            a,b=uv.min(0),uv.max(0); w=min(3840,b[0])-max(0,a[0]); h=min(2160,b[1])-max(0,a[1])
            if w<200 or h<150: continue
            r=np.linalg.norm(q.mean(0)-np.array(c[:3])); out.append(f'{n} {v.focal(c[5])/r:.0f}px/m u{a[0]:.0f}-{b[0]:.0f} v{a[1]:.0f}-{b[1]:.0f}')
        if out: print(f'{f}:{s} cam {c[0]:.0f} {c[1]:.0f} {c[2]:.0f} yaw {c[3]:.0f}',' | '.join(out))
