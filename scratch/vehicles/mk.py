# film views + close-ups -> list for --shots.   python3 mk.py out.txt [film|close|all]
import json,sys,numpy as np,re
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99'
P=json.load(open(W+'/poses_mine.json')); src=open(W+'/tools/video_match.py').read()
LIGHT=eval(re.search(r'^LIGHT\s*=\s*(.*?)(?:\s+#.*)?$',src,re.M).group(1))
def light(s): d=float(np.interp(float(s),*zip(*LIGHT))); return 'overcast' if d<.05 else f'evening:{d:.2f}'
HAND={2224:[-120.75,-62.0,41.85,84,4.5,55.5,-1.5],2232:[-121.0,-49.0,41.95,86,6.5,55.5,0],2240:[-121.0,-37.4,42.2,84,7,55.5,0],2280:[-139.0,2.0,42.9,181,6,55.5,0],2318:[-158.9,15.9,42.6,-78,7,55.5,0],2324:[-160.2,22.0,42.6,72,8,55.5,0],2330:[-159.6,28.5,42.2,71,4,55.5,0],14:[-125.3,-105.5,41.6,150,6,55.5,0],2212:[-121.5,-73.5,42.3,-84,6,55.5,0]}
F=[10,14,16,960,964,2184,2226,2232,2240,2282,2310,2312,2318,2330,2344,2346]
L=[]
for s in F:
    c=P.get(str(s)) or HAND[s]; L.append(f"f{s:04d} {light(s)} "+' '.join('%.4f'%v for v in c))
C=json.load(open(sys.argv[0].replace('mk.py','close.json')))
K=[f"{n} {p} "+' '.join('%.3f'%v for v in c) for n,p,c in C]
m=sys.argv[2] if len(sys.argv)>2 else 'all'
open(sys.argv[1],'w').write('\n'.join((L if m!='close' else [])+(K if m!='film' else []))+'\n')
