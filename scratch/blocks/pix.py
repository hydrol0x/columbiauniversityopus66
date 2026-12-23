# pix.py VIEW x|y=VALUE U,V ... : where the ray through a pixel of the 4K picture meets a plane x=.. or y=..
import sys,os,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,os.getcwd()+'/tools']
import film as F, video_match as v
f,s=F.view(sys.argv[1]); c=F.cam(f,s); F.size(3840,2160); ax,val=sys.argv[2].split('='); k='xyz'.index(ax); print('camera',np.round(c,2))
for q in sys.argv[3:]:
    p=np.array([list(map(float,q.split(',')))]); d=v.unproject(p,np.array([1.]),c)[0]-np.array(c[:3]); t=(float(val)-c[k])/d[k]; print(q,'->',np.round(np.array(c[:3])+d*t,2),'dist %.1f'%(t*np.linalg.norm(d)))
