import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4c1237d7519643c6/tools'); import fetch_scans as f, concurrent.futures as cf, os
f.index('/tmp/claude-0/s/948675706019/scratchpad/texstreet/src'); L=sys.argv[1:]
os.makedirs('/tmp/claude-0/s/948675706019/scratchpad/texstreet/prev',exist_ok=True)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(f.one,[('/tmp/claude-0/s/948675706019/scratchpad/texstreet/prev',n,'basecolor') for n in L]): print(r,flush=True)
