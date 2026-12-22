import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools/blender')
from figurelib import *
S='/tmp/claude-0/s/948675706019/scratchpad/agentA/'; reset()
fem=float(sys.argv[-1]); k=.335
G=Grid((-.17,-.20,-.16),(.17,.20,.38),.0022); head(G,np.eye(3),(0,0,0),k,fem=fem)
o=G.mesh('h',mat('GRANITE'),[60000])[0]; o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.38,.33,1)
preview(S+'h1.png',[o],cam=(0,-1.7,.17),look=(0,0,.15),res=(520,620),samples=24,lens=90); preview(S+'h2.png',[o],cam=(-1.1,-1.3,.17),look=(0,0,.15),res=(520,620),samples=20,lens=90); preview(S+'h3.png',[o],cam=(-1.7,0,.17),look=(0,0,.15),res=(520,620),samples=20,lens=90)
