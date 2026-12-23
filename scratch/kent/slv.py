# slv.py sec=x,y,z,yaw,pitch ...   solve frames from a guess and keep the good ones in poses_mine.json
import sys,json,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a19da075aea6dd496'; sys.path.insert(0,R+'/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'; e=v.Engine(S+'/kent/work',tex=256,frames=1); P=json.load(open(R+'/poses_mine.json'))
for a in sys.argv[1:]:
    s,c=a.split('='); c=[float(q) for q in c.split(',')]; c=c[:5]+[v.FOV]+(c[5:] or [0]); img=cv2.imread(f'{S}/all/f_{int(s)//2+1:04d}.jpg'); r=v.solve(e,img,c,v.K1,rounds=4)
    print(s,'OK' if r['ok'] else 'no',r['n'],r['inl'],'%.2f'%r['res'],np.round(r['cam'],2),flush=True)
    if r['ok']: P[s]=[round(float(q),3) for q in r['cam']]
e.close(); json.dump(P,open(R+'/poses_mine.json','w'))
