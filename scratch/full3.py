import sys,os,cv2,numpy as np,json
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/mrg/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; K=json.load(open(S+'poses_pool.json')); O=S+'full3/'; H=int(sys.argv[1])
eng=v.Engine(O+'w%d'%H,tex=512,frames=4); out=open(O+'scores%d.txt'%H,'w')
for s in sorted(K,key=float)[H::6]:
    if float(s)%2: continue
    p=S+f'all/f_{int(float(s))//2+1:04d}.jpg'
    if not os.path.exists(p): continue
    u=v.undistort(cv2.imread(p),v.FOV,v.K1); w=eng.shot('s',K[s],v.light(s)); r=w.rgb; c,e,_,_=v.score(u,r); cv2.imwrite(O+f'{int(float(s)):04d}.jpg',np.hstack([u,r])); np.savez_compressed(O+f'{int(float(s)):04d}.npz',id=w.id,z=(w.z*50).clip(0,65000).astype(np.uint16)); print(int(float(s)),round(c,1),round(e,3),file=out,flush=True)
eng.close()
