# fv.py OUT.jpg SEC|name:x,y,z,yaw,pitch[,fov] ...   film | quick look, using solved cameras
import sys,os,json,subprocess,numpy as np,cv2
W_='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b'; S='/tmp/claude-0/s/948675706019/scratchpad'
sys.path.insert(0,W_+'/tools'); import video_match as v
P=json.load(open(W_+'/poses_mine.json')); out=sys.argv[1]; L=[]; N=[]
crop=None
for a in sys.argv[2:]:
    if a.startswith('crop='): crop=list(map(int,a[5:].split(','))); continue
    if ':' in a: n,c=a.split(':'); c=list(map(float,c.split(','))); c=c[:5]+[c[5] if len(c)>5 else 55.5,0]
    else: n=a; c=P[a]
    B=v.basis(c[3],c[4],c[6]); L.append(' '.join([n]+['%.6f'%q for q in list(c[:3])+list(B.ravel())+[v.focal(c[5])]])); N.append(n)
d=S+'/blocks/fv/out'; os.makedirs(d,exist_ok=True); open(d+'/list.txt','w').write('\n'.join(L)+'\n')
subprocess.run([S+'/blocks/fv/fastview',d+'/list.txt',d,'1280','720'],check=True,cwd=W_)
rows=[]
for n in N:
    b=cv2.imread(f'{d}/{n}.ppm')
    if n.isdigit():
        f=cv2.imread(f'{S}/all/f_{int(n)//2+1:04d}.jpg'); u=cv2.resize(v.undistort(f,v.FOV,v.K1),(1280,720),interpolation=cv2.INTER_CUBIC); 
        if crop: x0,y0,x1,y1=[2*q for q in crop]; u=u[y0:y1,x0:x1]; b=b[y0:y1,x0:x1]
        rows.append(np.hstack([u,b]))
    else: rows.append(b)
w=max(r.shape[1] for r in rows); rows=[cv2.copyMakeBorder(r,0,4,0,w-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]
o=np.vstack(rows)
if o.shape[1]>2000: o=cv2.resize(o,None,fx=2000/o.shape[1],fy=2000/o.shape[1],interpolation=cv2.INTER_AREA)
cv2.imwrite(out,o,[1,90])
