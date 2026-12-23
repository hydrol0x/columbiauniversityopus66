"""clk.py VIEW X,Y,Z ... : pixel of world points"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/halls'); from pnp import *
f,s=F.view(sys.argv[1]); c=F.poses(f)[s]
for a in sys.argv[2:]: p=[float(q) for q in a.split(',')]; print(a,proj([p],c)[0].round(0))
