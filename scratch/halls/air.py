"""air.py OUT name=x,y,z,tx,ty,tz[,fov] ... : our model from anywhere, looking at a point (1600x1000)"""
import sys,os,math,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
D=sys.argv[1]; os.makedirs(D,exist_ok=True); F.size(1600,1000); PRE=os.environ.get('PRE') or F.preset('drone1','24'); e=v.Engine('/tmp/air%d'%os.getpid(),tex=1024,frames=10)
for a in sys.argv[2:]:
    n,q=a.split('='); q=[float(t) for t in q.split(',')]; p=np.array(q[:3]); t=np.array(q[3:6]); d=t-p; d/=np.linalg.norm(d); best=None
    pit=math.degrees(math.asin(d[2]))
    for yaw in range(360):
        B=v.basis(yaw,pit,0); s=B[2]@d
        if best is None or s>best[0]: best=(s,yaw)
    y0=best[1]; best=max((v.basis(y0+k*.05,pit,0)[2]@d,y0+k*.05) for k in range(-20,21)); cam=[*q[:3],best[1],pit,q[6] if len(q)>6 else 60,0]
    r=e.shot('s',cam,PRE).rgb; cv2.imwrite(f'{D}/{n}.jpg',r,[1,90])
e.close(); print('air done')
