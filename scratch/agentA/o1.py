import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools/blender')
from ornaments import *
S='/tmp/claude-0/s/948675706019/scratchpad/agentA/o/'
reset(); L=lionmask(1500); preview(S+'lm.png',[L],cam=(.25,-1.5,.1),look=(0,0,0),res=(500,500),samples=20)
reset(); L=modillion(0); preview(S+'mo.png',[L],cam=(-.7,-1.1,-.5),look=(0,.25,.2),res=(500,500),samples=20)
reset(); L=curl(0); preview(S+'cu.png',[L],cam=(5,-13,1.6),look=(0,0,1.2),res=(700,450),samples=20)
