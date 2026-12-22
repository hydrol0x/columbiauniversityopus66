# col.py TAG SEC:fx0,fy0,fx1,fy1:rx0,ry0,rx1,ry1 ... : 70th percentile colours (RGB) of film and render patches, 640x360 pixels
import sys,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'
for a in sys.argv[2:]:
    n,f,r=a.split(':'); I=v.undistort(cv2.resize(cv2.imread(f'{S}/all/f_{int(n)//2+1:04d}.jpg'),(640,360)),v.FOV,v.K1); J=cv2.resize(cv2.imread(f'{S}/blocks/r/{sys.argv[1]}/{n}.jpg'),(640,360),interpolation=cv2.INTER_AREA); o=[]
    for im,b in ((I,f),(J,r)): x0,y0,x1,y1=map(int,b.split(',')); p=im[y0:y1,x0:x1].reshape(-1,3); o.append(np.percentile(p,65,axis=0)[::-1].round().astype(int))
    print(n,'film',o[0],'ours',o[1],'ratio lin',((o[0]/255.)**2.2/(o[1]/255.)**2.2).round(2))
