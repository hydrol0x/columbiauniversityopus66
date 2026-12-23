# wall.py DIR NAME u v [u v ...] : world points of a MEASURE=1 render (640x360)
import sys, math; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a26177879233e5b15/tools'); import numpy as np, video_match as v
w=v.read(f"{sys.argv[1]}/{sys.argv[2]}"); c=w.cam.copy(); c[[3,4,6]]=np.degrees(c[[3,4,6]]); a=list(map(int,sys.argv[3:])); print("cam",c.round(3))
for u,t in zip(a[::2],a[1::2]): print((u,t),v.unproject(np.array([[u,t]],float),np.array([w.z[t,u]]),c)[0].round(3),w.id[t,u])
