"""leafset.py prep | sheet DIR [names] OUT : film frames in leaf against ours"""
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; T=S+'trees/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a96b0cb63142c1c03/tools'); sys.path.insert(0,S); import video_match as v
P=json.load(open(S+'refvid/kid.poses.json')); L=json.load(open(S+'refvid/lens.json')); 
W=[72,96,288,294,300,346,352,360,460,466,472,580,586,592,642,700,706,1284,1290,1402,1408,1460,1466,1472,1694,1700,1706,2276,2282,2336,2342,2394,2452,2458,2636,2642]
if sys.argv[1]=='prep':
    os.makedirs(T+'lf/film',exist_ok=True); v.FOV,v.K1,v.K2=L['kid']; v.W,v.H=3840,2160; ok=[]
    for s in W:
        c=min(P,key=lambda k:abs(int(k)-s)); 
        if abs(int(c)-s)>4 or c in ok: continue
        ok.append(c); i=v.undistort(cv2.imread(S+'refvid/kid/f_%04d.jpg'%(int(c)//2+1)),v.FOV,v.K1); cv2.imwrite(T+'lf/film/k%s.jpg'%c,cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA),[1,92])
    print(L['kid'],ok); json.dump(ok,open(T+'lf/ok.json','w'))
    t=[cv2.putText(cv2.resize(cv2.imread(T+'lf/film/k%s.jpg'%c),(480,270),interpolation=cv2.INTER_AREA),c,(5,22),0,.7,(0,255,255),2) for c in ok]
    while len(t)%4: t.append(t[0]*0)
    cv2.imwrite(T+'g1.jpg',np.vstack([np.hstack(t[k:k+4]) for k in range(0,len(t),4)]))
