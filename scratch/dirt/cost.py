import sys,re,numpy as np
D={'ON':{},'OFF':{}}; m=None
for l in open(sys.argv[1]):
    if re.match(r'^(ON|OFF) \d',l): m=l.split()[0]; continue
    if '|' not in l or l.startswith('GPU'): continue
    n=l[:13].strip(); v=[float(x) for x in l[13:].split('|')[0].split()]
    if len(v)==13: D[m].setdefault(n,[]).append(v[3])
print('static pass, ms: with | without | difference of the medians, and of the smallest')
A=[];B=[]
for n in D['ON']:
    a,b=D['ON'][n],D['OFF'].get(n,[np.nan]); A.append(np.median(a)-np.median(b)); B.append(min(a)-min(b)); print('%-14s %-20s %-20s %+.2f %+.2f'%(n,' '.join('%.2f'%x for x in a),' '.join('%.2f'%x for x in b),A[-1],B[-1]))
print('median over places %+.3f, of the smallest %+.3f'%(np.median(A),np.median(B)))
