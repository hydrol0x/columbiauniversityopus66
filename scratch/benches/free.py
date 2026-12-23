# free.py OUTDIR name:x,y,z,yaw,pitch,fov ...   our world from any camera (light of tour 316)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2; v=F.v
o=sys.argv[1]; os.makedirs(o,exist_ok=True); F.size(1920,1080); e=v.Engine('/tmp/bench%d'%os.getpid(),tex=1024,frames=8); F.lens('tour'); ref=os.environ.get('REF','316')
for q in sys.argv[2:]:
    n,c=q.split(':'); c=[float(t) for t in c.split(',')]; k=list(F.cam('tour',ref)); k[:len(c)]=c; k[-1]=0 if len(k)>6 else k[-1]; cv2.imwrite(f'{o}/{n}.jpg',e.shot('s',k,F.preset('tour',ref)).rgb,[1,92])
e.close(); print('ok')
