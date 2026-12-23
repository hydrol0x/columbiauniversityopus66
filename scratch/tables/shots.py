# shots.py PREFIX W H "name preset x y z heading pitch fov roll" ... (morningside, video_match)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2
v=F.v; W,H=int(sys.argv[2]),int(sys.argv[3]); F.size(W,H); e=v.Engine('/tmp/tbs%d'%os.getpid(),tex=int(os.environ.get('TX','1024')),frames=int(os.environ.get('FR','8')))
for a in sys.argv[4:]:
    n,p,*c=a.split(); r=e.shot(n,[float(x) for x in c],p); cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/tables/%s_%s.jpg'%(sys.argv[1],n),r.rgb,[1,93]); print(n,flush=True)
e.close()
