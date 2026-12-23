# video_match (this word sends the script to the rented machine)
# rr.py TAG VIEW ... : render the 4K views, save full film (once) and ours; extra "name=preset,x,y,z,yaw,pitch,fov" for free cameras (z height above sea). run via slot from the work tree
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
tag=sys.argv[1]; D=S+'plants/r/'+tag; os.makedirs(D,exist_ok=True); os.makedirs(S+'plants/r/film',exist_ok=True)
F.size(3840,2160); e=v.Engine('/tmp/plr%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=int(os.environ.get('FR','14')))
for q in sys.argv[2:]:
    if '=' in q:
        n,c=q.split('='); c=c.split(','); r=e.shot('s',[*map(float,c[1:]),0.] if len(c)==7 else [*map(float,c[1:])],c[0]); cv2.imwrite(f'{D}/{n}.jpg',r.rgb,[1,93]); continue
    f,s=F.view(q); o=f'{S}plants/r/film/{f}_{int(s):04d}.jpg'
    if not os.path.exists(o): cv2.imwrite(o,F.film(f,s),[1,94])
    if s not in F.poses(f): print(q,'has no camera; near',sorted(F.poses(f),key=lambda k:abs(int(k)-int(s)))[:4]); continue
    r=e.shot('s',F.cam(f,s),F.preset(f,s)); cv2.imwrite(f'{D}/{f}_{int(s):04d}.jpg',r.rgb,[1,93])
e.close()
