import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from tri import *
for s in ('0','4','6','8','10','2172','2176','2196','2204'): print(s,[round(float(q),2) for q in P[s]])
SL={'0':(449.1,105.8),'4':(248.6,107.1),'6':(128.1,232.2),'2172':(279.2,9.1)}
for a in ('0','4','6'): print('S lamp',a,'2172',meet((a,*SL[a]),('2172',*SL['2172'])))
z=40.25
for s,u,w in (('0',21,267.8),('4',420.1,267.3),('0',227,268),('0',449,268)): print(s,u,ground((s,u,w),z))
