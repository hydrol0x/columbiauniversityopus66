# close view (video_match engine): cshot.py OUT ex,ey,ez tx,ty,tz fov [u,v ...]
import sys,cv2,math,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
e3=list(map(float,sys.argv[2].split(','))); t3=list(map(float,sys.argv[3].split(','))); d=[t3[i]-e3[i] for i in range(3)]; yaw=math.degrees(math.atan2(d[1],d[0])); pit=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))); c=e3+[yaw,pit,float(sys.argv[4]),0]
print("start",c,flush=True); F.size(1600,1000); e=v.Engine('/tmp/filmk4np_c',tex=2048,frames=14); r=e.shot('s',c,'overcast'); print("shot",flush=True); cv2.imwrite(sys.argv[1],r.rgb,[1,92])
for a in sys.argv[5:]:
    u,w=map(int,a.split(',')); print((u,w),v.unproject(np.array([[u+.5,w+.5]],float),np.array([float(r.z[w,u])]),c).round(3).tolist())
print([k for k in dir(r) if k[0]!="_"]); np.save("/tmp/claude-0/s/948675706019/scratchpad/northplaza/cs_z.npy",r.z[440:640,720:920])
e.close(); print('done')
