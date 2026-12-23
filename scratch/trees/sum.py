import re,json,numpy as np
def rd(f): return {l.split(':')[0]:[int(q) for q in re.findall(r'(\d+) static \+ (\d+)',l)[0]] for l in open(f)}
b,a,n,m=rd('tris_b.log'),rd('tris_a.log'),rd('tris_a1.log'),rd('tris_b1.log')
for k in b: print(k,'main %.2f M, now %.2f M, without trees and plants main %.2f now %.2f'%(sum(b[k])/1e6,sum(a[k])/1e6,sum(m[k])/1e6,sum(n[k])/1e6))
print('mean %.3f %.3f'%(np.mean([sum(v) for v in b.values()])/1e6,np.mean([sum(v) for v in a.values()])/1e6))
P=json.load(open('pb/scores.json')); Q=json.load(open('pa/scores.json')); h=[k for k in Q if k.endswith('h')]; o=[k for k in Q if not k.endswith('h')]
for n_,k in (('pool',o),('corrected',h),('all',o+h)): p=np.array([P[q] for q in k]); q=np.array([Q[q] for q in k]); d=q-p; print(n_,len(k),p.mean(0).round(3),q.mean(0).round(3),'better in',(d<0).sum(0),'standard error of the change',(d.std(0,ddof=1)/len(k)**.5).round(3))
print(' '.join('%s:%.1f/%.3f>%.1f/%.3f'%(k,*P[k],*Q[k]) for k in o+h))
