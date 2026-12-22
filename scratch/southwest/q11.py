from m import *
g=ground((1864,600,293),40.78); print('gap end foot',g[:2], 'h', h(1864,600,214,g[:2]))
g=ground((1864,78,316),40.8); print('W hedge S end foot',g[:2], h(1864,82,243,g[:2]))
z=39.5
for n,u,v in (('table1',306,312),('chair1',274,310),('chair1b',296,322),('table2 grp',245,276),('chair',234,275),('sign foot',68,358),('sign top',85,308),('bench1',160,330),('bench2',185,300)): print(n,ground((1912,u,v),z)[:2])
print('sign board', [top(1912,u,v,y=-150.6) for u,v in ((75,312),(92,308),(92,350))])
