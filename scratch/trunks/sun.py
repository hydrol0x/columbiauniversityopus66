# sun.py OUT PRESET W H name:x,y,dist,az,z,pitch,fov ... : looks at the tree at x,y from dist metres in direction az (degrees, from the tree); eye 1.6 m above ground unless z given
import sys,os,math,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7e6fca14f9f468f5'; sys.path.insert(0,R+'/tools'); import video_match as v; v.R=R
out,pr,W,H=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); v.W,v.H=W,H; e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/sun%d'%os.getpid(),tex=2048,frames=14); r=[]
for q in sys.argv[5:]:
    x,y,d,az,z,pi,fov=[float(k) for k in q.split(',')]; a=math.radians(az); r.append(e.shot('s%d'%len(r),[x+d*math.cos(a),y+d*math.sin(a),z,(az+180)%360,pi,fov,0],pr).rgb)
e.close(); cv2.imwrite(out,np.hstack(r),[1,90])
