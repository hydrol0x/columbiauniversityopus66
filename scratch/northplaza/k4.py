# film and ours in 4K for many views, kept as jpg: k4.py TAG VIEW...   (uses film.py)
# runs video_match engine (keeps slot on the graphics machine)
import sys,os,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
os.makedirs(sys.argv[1],exist_ok=True); import json; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'; PM=json.load(open(W+'poses_mine.json')); OV={k:PM[k] for k in ('552','474','488') if k in PM}; OV.update(json.load(open(S+'northplaza/fit4.json'))); O=sys.argv[1].rstrip('/')+'/'; tag=sys.argv[2]; F.size(3840,2160); e=None
for q in sys.argv[3:]:
    f,s=F.view(q if ':' in q else 'tour:'+q)
    try: c=F.cam(f,s)
    except SystemExit as x: print(x); continue
    if f=='tour' and str(s) in OV: c=type(c)(OV[str(s)]) if not isinstance(c,(list,tuple)) else type(c)(OV[str(s)])
    if not os.path.exists(O+f'{f}_{s}_film.jpg'): cv2.imwrite(O+f'{f}_{s}_film.jpg',F.film(f,s),[1,93])
    F.size(3840,2160); e=e or v.Engine('/tmp/filmk4np',tex=2048,frames=12); r=e.shot('s',c,F.preset(f,s)); cv2.imwrite(O+f'{f}_{s}_{tag}.jpg',r.rgb,[1,92])
e and e.close(); print('done')
