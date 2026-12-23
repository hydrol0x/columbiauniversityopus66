import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import fetch_refs as F
for u,o in [a.split('|') for a in sys.argv[1:]]:
    b=F.get(u); print(o,len(b)); open(o,'wb').write(b)
