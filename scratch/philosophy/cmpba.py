# side by side of a sharpened still and a render from the bundle-adjusted camera
import sys,json,os,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a09b1d61d39706694/tools'); import video_match as v
P='/tmp/claude-0/s/948675706019/scratchpad/philosophy/'; C={k:[*c[:5],55.5,c[5]] for k,c in json.load(open(P+'ba.json'))['C'].items()}; C.update(json.load(open(P+'ba_w.json')))
q=json.load(open(P+'ba_s.json')); q=q.get('C',q)
for k,c in q.items(): C[k]=c if len(c)==7 else [*c[:5],55.5,c[5]]
out=sys.argv[1]; os.makedirs(out,exist_ok=True); K1=v.K1; W0,H0=960,540
v.W,v.H=W0,H0; e=v.Engine(out+'/w',tex=512,frames=5)
for s in sys.argv[2:]:
    r=e.shot('s',C[s]).rgb; a=cv2.resize(cv2.imread(P+'sr/%s.png'%s),(W0,H0),interpolation=cv2.INTER_AREA); u=v.undistort(a,v.FOV,K1); cv2.imwrite(f'{out}/b{s}.jpg',np.hstack([u,r])); print(s,np.round(C[s],2))
e.close()
