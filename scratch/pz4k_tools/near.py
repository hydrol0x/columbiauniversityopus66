import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,numpy as np; v=film.v
for a in sys.argv[1:]:
    p=np.array([[float(q) for q in a.split(',')]]); rows=[]
    for f in ('feb21','kid','drone1','drone2','alumni'):
        P=film.poses(f); film.lens(f); film.size(3840,2160)
        for s,c in P.items():
            uv,d=v.project(p,c); u,w=uv[0]
            if d[0]<.5 or not(100<u<3740 and 100<w<2060): continue
            r=np.linalg.norm(p[0]-np.array(c[:3])); rows.append((v.focal(c[5])/r,f'{f}:{s} {v.focal(c[5])/r:.0f}px/m {r:.0f}m at {u:.0f},{w:.0f} from {c[0]:.0f},{c[1]:.0f},{c[2]:.0f}'))
    rows.sort(key=lambda t:-t[0]); print('==',a); print('\n'.join(r[1] for r in rows[:9]))
