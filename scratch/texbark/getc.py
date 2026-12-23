import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a12f263c90ebab3c6/tools'); import fetch_scans as f, concurrent.futures as cf
import time,re
def res(q):
    for t in range(12):
        r=f.S.get(f.B+q.path,headers={'Range':'bytes=0-0'},allow_redirects=False,timeout=30)
        if 'location' in r.headers: q.url=r.headers['location'];q.n=int(r.headers['x-linked-size']); return
        m=re.search(r't=(\d+)',r.headers.get('ratelimit','')); time.sleep(min(300,int(m.group(1)) if m else 30)+2)
f.RF.res=res
out=sys.argv[1]; cols=sys.argv[2].split(','); f.index(out)
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(f.one,[(out,n,c) for n in sys.argv[3:] if f.IDX.get(n,{}).get('license')=='CC0' for c in cols]): print(r,flush=True)
