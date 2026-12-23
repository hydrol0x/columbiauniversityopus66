import json,subprocess,os,sys
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acf33857333232c13'; T='/tmp/claude-0/s/948675706019/scratchpad/trees/'; P=json.load(open(R+'/poses_mine.json'))
o=T+sys.argv[1]; os.makedirs(o,exist_ok=True); b=sys.argv[2]; cwd=sys.argv[3]
open(o+'/l.txt','w').write(''.join('s%s overcast %.3f %.3f %.3f %.3f %.3f %.2f %.3f\n'%((s,)+tuple(P[s])) for s in sys.argv[4:]))
r=subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24',b,'--tex','512','--shots',o+'/l.txt',o,'--size','960','540','--frames','2'],capture_output=True,text=True,cwd=cwd,env=dict(os.environ,DRAWSTATS='1')); open(o+'/log.txt','w').write(r.stderr+r.stdout); print((r.stderr+r.stdout)[-3000:])
