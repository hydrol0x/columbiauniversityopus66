# recover the last python heredoc that contains a marker: rec.py MARKER OUT
import json,sys
F='/root/.claude/projects/-home-user-columbiauniversityopus66/dab9f69e-3205-537a-a294-760f546510f1/subagents/agent-aa82c58ea578d56d0.jsonl'; last=None
for l in open(F):
    d=json.loads(l); c=d.get('message',{}).get('content')
    if isinstance(c,list):
        for q in c:
            k=q.get('input',{}).get('command','') if q.get('type')=='tool_use' else ''
            if sys.argv[1] in k and "python3 - <<'E'" in k and 'rec.py' not in k: last=k
open(sys.argv[2],'w').write(last.split("<<'E'\n",1)[1].split("\nE\n",1)[0])
