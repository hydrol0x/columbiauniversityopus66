import numpy as np,struct
from scipy.ndimage import map_coordinates
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy')
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3/assets/world/terrain.bin','rb').read()
x0,y0,st,nx,ny=struct.unpack('<fffii',d[:20]); Z=np.frombuffer(d,np.float32,nx*ny,20).reshape(ny,nx)
xs=list(range(-172,-116,4)); print('      ',' '.join('%5d'%x for x in xs))
for y in range(-300,-20,10):
    r=[]
    for x in xs:
        q=P[(abs(P[:,0]-x)<2)&(abs(P[:,1]-y)<2)]
        if len(q)<5: r.append('  .  '); continue
        h=map_coordinates(Z,[(q[:,1]-y0)/st,(q[:,0]-x0)/st],order=1); r.append('%5.2f'%np.median(h-q[:,2]))
    print('%5d '%y,' '.join(r))
