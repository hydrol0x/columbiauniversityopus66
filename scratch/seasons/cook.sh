#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; . $S/env.sh
$SLOT ninja -C build 2>&1 | grep -E "error|FAILED|warning: unused"; echo built
$SLOT python3 tools/cook_world.py $S/raw assets/world </dev/null > $S/seasons/cook.log 2>&1; echo "cooked $?"
git show mrg:assets/world/features.json > $S/seasons/f0.json; python3 - <<'P'
import json
a=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/seasons/f0.json')); b=json.load(open('assets/world/features.json'))
for k in b:
    if a.get(k)!=b[k]:
        print(k,len(a[k]),len(b[k]))
        if k=='trees': A={json.dumps(x) for x in a[k]}; B={json.dumps(x) for x in b[k]}; print('gone',len(A-B),'new',sorted(B-A))
P
rm $S/seasons/f0.json; git diff --stat mrg -- assets
