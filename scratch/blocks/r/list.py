# list.py OUTLIST SEC|name:x,y,z,yaw,pitch[,fov] ...  camera lines for --shots
import sys,os; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b/tools'); import json,video_match as v
P=json.load(open(os.environ['POSES'])); L=[]
for a in sys.argv[2:]:
    if ':' in a: n,c=a.split(':'); c=list(map(float,c.split(','))); L.append(f"{n} {os.environ.get('LIGHT','overcast')} "+' '.join('%.4f'%q for q in c+([55.5] if len(c)<6 else [])))
    else: L.append(f"{a} {v.light(a)} "+' '.join('%.4f'%q for q in P[a]))
open(sys.argv[1],'w').write('\n'.join(L)+'\n')
