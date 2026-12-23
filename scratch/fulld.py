import sys,os,cv2,numpy as np,json
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/mrg/tools'); import video_match as v
os.environ['FILMCAM']='0'; os.environ['NOPICS']='1'
S='/tmp/claude-0/s/948675706019/scratchpad/'; O=S+'fulld/'; LENS=json.load(open(S+'refvid/lens.json')); print(LENS,v.W,v.H,flush=True)
eng=v.Engine(O+'w',tex=512,frames=4); out=open(O+'scores.txt','w'); PO={}
for f,n,b in (('drone1',16,10000),('drone2',26,20000)):
    P=json.load(open(S+f'refvid/{f}.poses.json')); k=sorted(P,key=int); v.FOV,v.K1,v.K2=LENS[f]
    for i in np.linspace(0,len(k)-1,n):
        s=k[int(i)]; u=v.undistort(cv2.resize(cv2.imread(S+f'refvid/{f}/f_{int(s)//2+1:04d}.jpg'),(1280,720),interpolation=cv2.INTER_AREA),v.FOV,v.K1); w=eng.shot('s',P[s][:6],'overcast'); K=b+int(s); PO[K]=P[s]
        if u.shape!=w.rgb.shape: u=cv2.resize(u,(w.rgb.shape[1],w.rgb.shape[0]),interpolation=cv2.INTER_AREA)
        c,e,_,_=v.score(u,w.rgb); cv2.imwrite(O+f'{K:04d}.jpg',np.hstack([u,w.rgb])); np.savez_compressed(O+f'{K:04d}.npz',id=w.id); print(K,round(c,1),round(e,3),file=out,flush=True); json.dump(PO,open(O+'poses.json','w'))
eng.close()
