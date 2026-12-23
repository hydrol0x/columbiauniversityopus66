# our picture from the owner's camera (p54u.json): video_match engine: ushot.py TAG [preset]
import sys,os,cv2,json,math,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
c=json.load(open(S+'northplaza/p54u.json')); F.size(2000,1126); e=v.Engine('/tmp/filmk4np',tex=2048,frames=14); fov=2*math.degrees(math.atan(562.5/c[6])); r=e.shot('s',c[:5]+[fov,c[5]],sys.argv[2] if len(sys.argv)>2 else 'overcast'); cv2.imwrite(S+f'northplaza/v_{sys.argv[1]}.jpg',r.rgb,[1,94]); PX=[tuple(map(int,a.split(','))) for a in sys.argv[3:]]
for (u,w) in PX: print((u,w),v.unproject(np.array([[u+.5,w+.5]],float),np.array([float(r.z[w,u])]),c[:5]+[fov,c[5]]).round(2).tolist())
e.close(); print('done',r.rgb.shape)
