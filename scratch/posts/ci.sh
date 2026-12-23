# ci.sh "message": commit everything I own, props.cpp without the temporary dump
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c; S=/tmp/claude-0/s/948675706019/scratchpad/posts
git add shaders src tools assets/models assets/world
python3 - <<'P'
import subprocess
s=open('src/props.cpp').read(); src=open('/tmp/claude-0/s/948675706019/scratchpad/posts/dumpon.py').read(); ns={}; exec(src.split("if sys.argv[1]")[0].split("s=open(p).read();")[1] if False else src[src.index("A='"):src.index("if sys.argv")],ns); s=s.replace(ns['B'],ns['A']); assert 'TEMPDUMP' not in s
h=subprocess.run(['git','hash-object','-w','--stdin'],input=s.encode(),capture_output=True).stdout.decode().strip(); subprocess.run(['git','update-index','--cacheinfo','100644,'+h+',src/props.cpp'],check=True)
P
git status --short | head -40; git ls-files --stage assets/bake | head -2; printf '%s\n\n' "$1" > $S/msg.txt; cat $S/tr.txt >> $S/msg.txt; git commit -q -F $S/msg.txt; git log --oneline -1; git show HEAD:src/props.cpp | grep -c TEMPDUMP
