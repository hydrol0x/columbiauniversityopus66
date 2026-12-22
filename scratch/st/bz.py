# bronze vertices of all models whose blue is stronger than their red and green
import sys,glob; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); from mdl import load; import numpy as np
mats=open('tools/blender/mexport.py').read(); import re
i=int(sys.argv[1])
for p in sorted(glob.glob('assets/models/*.mdl')):
    try: L=load(p)
    except Exception as e: print('skip',p,e); continue
    v=L[0][2]; k=v[:,27]==i
    if k.any():
        c=v[k][:,24:27].astype(float)/255; c=c**2.2; q=c[:,2]/np.maximum(c[:,:2].max(1),1e-3); print(p.split('/')[-1],k.sum(),'max b ratio %.2f'%q.max())
