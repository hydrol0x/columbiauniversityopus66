# ray.py SEC axis=val "u v" ...   intersect pixel rays with x=, y= or z= planes
import sys,os,json,types
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/tools'); sys.modules['onnxruntime']=types.ModuleType('onnxruntime')
import video_match as V,numpy as np
K=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/poses_mine.json')); c=K[sys.argv[1]]; o=np.array(c[:3])
for a in sys.argv[2:]:
    t,*L=a.split(';'); ax,val=t.split('='); i='xyz'.index(ax); val=float(val); r=[]
    for q in L:
        u,v=map(float,q.split()); d=V.unproject(np.array([[u,v]]),np.array([1.]),c)[0]-o; p=o+d*(val-o[i])/d[i]; r.append('(%g %g)-> %.2f %.2f %.2f'%(u,v,*p))
    print(t,' | '.join(r))
