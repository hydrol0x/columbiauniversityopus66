import sys,json,time
from march import *
import form0
def base(h=.012,F=None):
    G=Grid((-.62,-1.55,1.12),(.62,1.50,3.0),h); form0.form(G,F or json.load(open('form.json'))); return G
if __name__=='__main__':
    import importlib; t=time.time(); G=base(.012); print(time.time()-t)
    sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender'); import b_statues as B
    z=np.load('lion_q.npz'); Q=z['Q']; Q=Q[Q[:,2]>1.21]; B.relief(G,Q,s=.014,lim=.10,keep=.25); G.f=np.maximum(G.f,0*G.f-9); print(time.time()-t)
    v=[look(G,(3.6,-2.6,2.1),(0,-.1,2.0),520,420,38),look(G,(-1.2,-4.2,2.0),(0,-.3,2.0),420,420,30),look(G,(4.4,.1,2.2),(0,0,2.0),520,420,38)]; print(time.time()-t); cv2.imwrite('m0.jpg',np.hstack(v))
