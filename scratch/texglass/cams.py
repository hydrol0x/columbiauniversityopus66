# close cameras in front of a pane seen in a solved frame: s u v (pixel in our half) dist, sideways shift, height above eye
import sys,json,math,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
K=json.load(open(S+'poses_pool.json'))
def cam(s,u,w,dist,side=0,dz=0,fov=62):
    n=np.load(S+f'full/{s:04d}.npz'); z=n['z'][w,u]/50.; nr=n['id'][w,u,1:4]/255.*2-1; nr[2]=0; nr/=np.linalg.norm(nr); k=K[str(s)]
    P=v.unproject(np.array([[u+.5,w+.5]],float),np.array([z],float),k)[0]; t=np.array([-nr[1],nr[0],0]); c=P+nr*dist+t*side; c[2]+=dz; d=P-c; return [*c.round(3),round(math.degrees(math.atan2(d[1],d[0])),2),round(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),2),fov], int(n['id'][w,u,0])-1
