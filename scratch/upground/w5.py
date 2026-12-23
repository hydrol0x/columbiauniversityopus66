import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from df import *
import subprocess
def hit(f,s,U,V,z): c,d=dray(f,s,U,V); t=(z-c[2])/d[2]; return round(float(c[0]+d[0]*t),2),round(float(c[1]+d[1]*t),2)
k=1.4752; F=lambda x,y:(550+x*k,915.5+y*k)
print(np.round(cam('tour','424'),2))
for n,p in [('wall SW corner base film',(560,497)),('ours corner',(1790-1288,517)),('wall W far base',(500,470)),('b1',(858,503)),('b2',(976,495)),('b3',(1088,490)),('slab corner',(485,507)),('slab E end',(690,500)),('tub left',(400,478)),('tub right',(470,478)),('lawn corner film',(1055,628)),('lawn corner ours',(2240-1288,640)),('wall back base (ramp mouth)',(340,418))]:
    print(n,hit('tour','424',*F(*p),46.2))
