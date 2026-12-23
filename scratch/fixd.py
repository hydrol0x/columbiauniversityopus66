import sys,cv2,numpy as np,json,glob
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/mrg/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; O=S+'fulld/'; L=json.load(open(S+'refvid/lens.json')); out=open(O+'scores.txt','w')
for p in sorted(glob.glob(O+'?????.jpg')):
    K=int(p[-9:-4]); f='drone1' if K<20000 else 'drone2'; s=K%10000; v.FOV,v.K1,v.K2=L[f]; w=cv2.imread(p)[:,640:]
    u=v.undistort(cv2.resize(cv2.imread(S+f'refvid/{f}/f_{s//2+1:04d}.jpg'),(640,360),interpolation=cv2.INTER_AREA),v.FOV,v.K1); c,e,_,_=v.score(u,w); cv2.imwrite(p,np.hstack([u,w])); print(K,round(c,1),round(e,3),file=out)
out.close()
