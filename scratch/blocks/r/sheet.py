# sheet.py OUT.jpg DIR[,DIR2..] NAME[@x0,y0,x1,y1] ... film | dir | dir2, crop in 640x360 pixels
import sys,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'; D=sys.argv[2].split(','); R=[]; WD=int(__import__('os').environ.get('WD','900'))
for a in sys.argv[3:]:
    n,_,c=a.partition('@'); c=list(map(int,c.split(','))) if c else [0,0,640,360]; I=[]
    if n.isdigit(): f=cv2.imread(f'{S}/all/f_{int(n)//2+1:04d}.jpg'); I.append(v.undistort(cv2.resize(f,(640,360)),v.FOV,v.K1))
    for d in D: I.append(cv2.imread(f'{S}/blocks/r/{d}/{n}.jpg'))
    J=[]
    for i in I: k=i.shape[1]/640; i=i[int(c[1]*k):int(c[3]*k),int(c[0]*k):int(c[2]*k)]; w=WD; h=int(w*(c[3]-c[1])/(c[2]-c[0])); J.append(cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA if i.shape[1]>w else cv2.INTER_CUBIC))
    R.append(np.hstack(J))
m=max(r.shape[1] for r in R); R=[cv2.copyMakeBorder(r,0,4,0,m-r.shape[1],cv2.BORDER_CONSTANT) for r in R]; o=np.vstack(R); cv2.imwrite(sys.argv[1],o,[1,88]); print(o.shape)
