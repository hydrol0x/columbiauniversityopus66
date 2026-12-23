import re,sys
f=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/948675706019/scratchpad/weather/cost.log'
R={};d=None;tab=None;H=None
for l in open(f):
    m=re.match(r'== NOWEATHER=(\d)',l)
    if m: d=int(m[1]);tab=None;H=None;continue
    if l.startswith('ms ') and 'cull' in l: tab=('H' if H else 'F');cols=l.split()[1:];continue
    if l.startswith('HALF'): H=1;continue
    if l.startswith(('THOUSANDS','FRAME')) or 'per pass' in l.lower() or re.match(r'[A-Z ]{9,}',l): tab=None
    if not tab or d is None: continue
    n=l[:14].strip(); v=l[14:].split()
    if len(v)!=len(cols) : continue
    v=dict(zip(cols,map(float,v))); R.setdefault((tab,n),{0:[],1:[]})[d].append((v['static']+v['things'],v['frame']))
for t in 'FH':
    print({'F':'full size','H':'half the pixels'}[t]); D=[]
    for (tt,n),r in R.items():
        if tt!=t: continue
        a=[x[0] for x in r[1]];b=[x[0] for x in r[0]]; D.append(min(b)-min(a)); print('  %-14s without %s  with %s  diff of best %+.2f  | frame %s / %s'%(n,a,b,min(b)-min(a),[x[1] for x in r[1]],[x[1] for x in r[0]]))
    if D: print('  mean %+.2f'%(sum(D)/len(D)))
