import sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; v=F.v
def ray(f,s,uv):      # camera position and ray through a 4K pixel
    F.lens(f); F.size(3840,2160); c=F.cam(f,s); P=v.unproject(np.array([uv],float),np.array([10.]),c)[0]; o=np.array(c[:3],float); return o,P-o
def on(f,s,uv,ax,val): o,d=ray(f,s,uv); return o+d*(val-o[ax])/d[ax]
