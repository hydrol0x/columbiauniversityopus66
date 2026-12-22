import json,glob
S='/tmp/claude-0/s/948675706019/scratchpad/'; a=json.load(open(S+'poses_pool.json')); n=len(a)
for f in glob.glob('/home/user/columbiauniversityopus66/.claude/worktrees/*/poses_mine.json'):
    try: b=json.load(open(f))
    except Exception: continue
    for k,v in b.items(): a.setdefault(k,v)
json.dump(a,open(S+'poses_pool.json','w')); print(n,'->',len(a))
