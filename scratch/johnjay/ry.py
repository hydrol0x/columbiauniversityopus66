# where along the entrance block's front (metres from its east corner) pixels of frame 1540 fall, for a given height
from pj import *
import json,math
P=json.load(open(W+'/poses_mine.json')); 
def cam(s): p=P[str(s)]; return p
def solve(sec,u,z,v0=None,y=-233.46):
    # scan x along the wall, find the point that projects to column u
    c=cam(sec); xs=np.arange(-3,45,.01); Q=np.array([[94.2-x,y+x*.0037,z] for x in xs]); uv,d=vm.project(Q,c,vm.K1); k=np.argmin(abs(uv[:,0]-u)+1e3*(d<=0)); return round(float(xs[k]),2),round(float(uv[k,1]),1)
if __name__=='__main__':
    print('1540 parapet z47.5',[(u,)+solve(1540,u,47.5) for u in (192,240,318,333,400,505,545)])
    print('1540 flutes z46.3',[(u,)+solve(1540,u,46.3) for u in (195,217,250,303)])
    print('1540 ornament z48',[(u,)+solve(1540,u,48.0) for u in (435,447,456)])
