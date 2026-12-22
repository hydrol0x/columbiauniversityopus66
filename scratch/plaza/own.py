# own.py OUT(abs) PRESETVIEW W H "x y z yaw pitch fov roll" ...
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, cv2, os, video_match as v
o,q,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); f,s=F.view(q); F.size(w,h); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/pz%d'%os.getpid(),tex=2048,frames=10)
import numpy as np; c0=F.cam(f,s)
for i,c in enumerate(sys.argv[5:]):
    c=[float(t) for t in c.split()]; r=e.shot('s',type(c0)(c) if not isinstance(c0,np.ndarray) else np.array(c),F.preset(f,s)); cv2.imwrite(o.replace('.jpg','_%d.jpg'%i),r.rgb,[1,93])
e.close()
