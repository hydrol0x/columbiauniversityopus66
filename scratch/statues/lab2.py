import sys,time; t=time.time()
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender')
from march import *
import b_statues as B
G=B.lion_volume(float(sys.argv[1])); print('vol',time.time()-t,G.n); np.savez('lionG.npz',f=G.f,lo=G.lo,h=G.h)
v=[look(G,(3.6,-2.6,2.2),(0,-.1,2.1),640,480,34),look(G,(1.1,-3.2,2.0),(-.04,-1.0,2.42),480,480,18),look(G,(4.4,.1,2.3),(0,0,2.1),640,480,32),look(G,(2.6,-2.2,2.2),(0,-.9,2.42),480,480,24)]; cv2.imwrite('m1.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])])); print(time.time()-t)
