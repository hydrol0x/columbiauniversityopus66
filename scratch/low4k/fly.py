"""fly.py OUTDIR PRESET name=x,y,z,yaw,pitch,fov ... : our model from any place (uses video_match.py, morningside)"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); a=sys.argv[1:]; sys.argv=['film.py']
import film as F; v=F.v
F.size(1920,1280); o=a[0]; os.makedirs(o,exist_ok=True); e=v.Engine('/tmp/fly%d'%os.getpid(),tex=2048,frames=14)
for q in a[2:]:
    n,c=q.split('='); r=e.shot('s',[float(k) for k in c.split(',')]+[0],a[1]); i=r.rgb; cv2.imwrite(f'{o}/{n}.jpg',i,[1,88])
e.close()
