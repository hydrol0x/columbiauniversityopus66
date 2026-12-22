import os,sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools/blender')
from columns import *
reset(); S='/tmp/claude-0/s/948675706019/scratchpad/agentA'
for n in sys.argv[sys.argv.index('--')+2:]:
    row=[r for r in TABLE if r[0]==n][0]; o=column(*row,lod=0); r=row[4]; H=row[2]
    preview(f'{S}/z1.png',[o],cam=(-.6*r,-7*r,H-3.0*r),look=(0,0,H-.75*r),res=(900,620),samples=24)
    preview(f'{S}/z2.png',[o],cam=(-5*r,-4.4*r,H-2.4*r),look=(0,0,H-.75*r),res=(700,620),samples=16)
