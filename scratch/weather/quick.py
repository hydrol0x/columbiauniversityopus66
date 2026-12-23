"""quick.log: static + things in ms on the full picture, without | with weathering; every run is shown so that the scatter can be seen"""
import re,numpy as np
R={};d=None;cols=None
for l in open('/tmp/claude-0/s/948675706019/scratchpad/weather/quick.log'):
    m=re.match(r'== NOWEATHER=(\d)',l)
    if m: d=int(m[1]);cols=None;continue
    if l.startswith('GPU ms'): cols=l.split('|')[0].split()[2:];continue
    if not cols or d is None: continue
    v=l[13:].split('|')[0].split()
    if len(v)<len(cols): continue
    try: v=dict(zip(cols,map(float,v)))
    except ValueError: continue
    R.setdefault(l[:13].strip(),{0:[],1:[]})[d].append(v['static']+v['things'])
D=[];M=[]
for n,r in R.items():
    if not r[0] or not r[1]: continue
    D.append(min(r[0])-min(r[1])); M.append(np.median(r[0])-np.median(r[1])); print('%-13s without %s | with %s | best %+.2f median %+.2f'%(n,' '.join('%.2f'%x for x in r[1]),' '.join('%.2f'%x for x in r[0]),D[-1],M[-1]))
print('mean over places: best %+.2f, median %+.2f'%(np.mean(D),np.mean(M)))
