"""rnd.py KEY[@preset] ... : renders solved cameras at 4K into r/KEY.jpg (run from the worktree through slot is done inside)"""
import sys,subprocess,os
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/westside'); from pnp import *
S='/tmp/claude-0/s/948675706019/scratchpad'; W=os.environ.get('RW','3840'); H=str(int(W)*9//16); o=S+'/westside/r'; os.makedirs(o,exist_ok=True); L=[]
for a in sys.argv[1:]:
    k,_,p=a.partition('@'); c=load(k); L.append(f"{k.replace(':','_')} {p or ('evening:0.5' if k[:4]=='tour' else 'overcast')} "+' '.join('%.4f'%v for v in c[:7]))
open(S+'/westside/r.txt','w').write('\n'.join(L)+'\n')
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acb0731bde0e00b76'
r=subprocess.run([S+'/slot','./build/morningside','--size',W,H,'--shots',S+'/westside/r.txt',o,'--frames',os.environ.get('FR','24')],cwd=R,capture_output=True,text=True); print(r.stdout[-500:],r.stderr[-900:])
