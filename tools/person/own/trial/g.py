#!/usr/bin/env python3
# g.py PATTERN before after files...: matches with that many characters round them
import re,sys
p,b,a=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for f in sys.argv[4:]:
    try: t=open(f,errors='replace').read()
    except Exception: continue
    last=-1
    for m in re.finditer(p,t):
        if m.start()<last: continue
        s=max(0,m.start()-b); e=min(len(t),m.end()+a); last=e
        print(f"[{f.split('/')[-1]}:{t.count(chr(10),0,m.start())+1}] "+t[s:e].replace('\n','\n   '))
