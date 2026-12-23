import sys; sys.argv=['x']; exec(open('/tmp/claude-0/s/948675706019/scratchpad/mudd/gnd.py').read().split("if __name__")[0])
f=lambda x,y:[(s,z) for s,z in at(x,y) if s not in('road','parkgrass') and z>20]
for y in (173,178,183,188,193,198): print('ams',y,f(119.2,y)[:2])
for x in (31,40,50,61,70,80,90,100,110,117): print('120',x,f(x,199.6)[:2])
for p in ((38,166),(42.4,164.3),(46,165),(47,163.5),(49.6,166.6),(51,166.8),(49.6,165),(36.2,170.7),(34,170),(36,184),(36,190),(35,196),(60,196.5)): print(p,f(*p)[:3])
