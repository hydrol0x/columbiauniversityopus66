import re,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/trees/'
def rd(f): return {l.split(':')[0]:[int(q) for q in re.findall(r'(\d+) static \+ (\d+)',l)[0]] for l in open(T+f)}
b,a=rd('tris2_b.log'),rd('tris2_a.log'); print(' '.join('%s %.2f>%.2f'%(k,sum(b[k])/1e6,sum(a[k])/1e6) for k in b)); print('mean %.3f %.3f'%(np.mean([sum(v) for v in b.values()])/1e6,np.mean([sum(v) for v in a.values()])/1e6))
