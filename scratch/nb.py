import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad')
import bl
B=bl.load()
near=[b for b in B if max(0,abs(b['c'][0])-120)**2+max(0,abs(b['c'][1]+30)-230)**2<150**2]
print(len(near), sum(1 for b in near if b['z1']-b['z0']>15))
for b in sorted([b for b in B if b['name'] and abs(b['c'][0])<520 and abs(b['c'][1])<720], key=lambda b:b['name']): print(b['bin'],b['name'][:38],[round(x) for x in b['c']],round(b['z0']),round(b['z1']),b['year'],b['mat'],len(b['S']),end=' | ')
