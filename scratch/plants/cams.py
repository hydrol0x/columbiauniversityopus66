import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
for q in sys.argv[1:]:
    f,s=F.view(q)
    try: print(q,F.preset(f,s),[round(float(x),2) for x in F.cam(f,s)])
    except Exception as e: print(q,'none',repr(e)[:80])
