import json,sys,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from frame import sp2loc,FT
raw=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/raw/b3d.json'))
for b in raw:
    if b['bin']=='1084473':
        for t,v in b['surf']:
            q=np.array(v).reshape(-1,3); x,y=sp2loc(q[:,0],q[:,1]); q=np.stack([x,y,q[:,2]*FT],1)
            if t in 'Rr': print(t,'z %.2f..%.2f'%(q[:,2].min(),q[:,2].max()),' '.join('(%.1f,%.1f)'%(a[0],a[1]) for a in (q[:-1] if len(q)<30 else q[:-1:3])))
