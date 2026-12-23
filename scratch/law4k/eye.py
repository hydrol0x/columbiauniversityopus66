# eye.py OUT W H preset  x,y,z,tx,ty,tz,fov ... : free cameras, looking from a point to a point; tiles 2 across
import sys,os,math,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.getcwd(); sys.path.insert(0,R+'/tools'); import video_match as v
v.R=R; o,W,H,pr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; v.W,v.H=W,H
e=v.Engine('/tmp/eye%d'%os.getpid(),tex=2048,frames=14); ims=[]
for q in sys.argv[5:]:
    x,y,z,a,b,c,f=map(float,q.split(',')); d=np.array([a-x,b-y,c-z]); yaw=math.degrees(math.atan2(d[1],d[0])); pit=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
    ims.append(e.shot('s',[x,y,z,yaw,pit,f,0],pr).rgb.copy())
e.close()
if len(ims)==1: cv2.imwrite(o,ims[0],[1,90])
else:
    if len(ims)&1: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(o,np.vstack([np.hstack(ims[k:k+2]) for k in range(0,len(ims),2)]),[1,90])
