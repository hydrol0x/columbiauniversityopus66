# dep.py X,Y,Z,YAW,PITCH,FOV u,v ... (1440x1080): the point seen
import sys,os,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
c=[float(q) for q in sys.argv[1].split(',')]+[0]; F.size(1440,1080); v.FOV,v.K1,v.K2=55.5,0,0
e=v.Engine('/tmp/dep%d'%os.getpid(),tex=512,frames=4); r=e.shot('s',c,'overcast'); e.close()
for a in sys.argv[2:]:
    x,y=map(int,a.split(',')); print(a,r.z[y,x],np.round(v.unproject(np.array([[x,y]],float),np.array([r.z[y,x]]),c),2).tolist(),r.rgb[y,x][::-1])
