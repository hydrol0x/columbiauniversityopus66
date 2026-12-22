from geo import *
np.set_printoptions(suppress=True,precision=2)
far=[(222,1558),(582,1504),(844,1470),(1112,1484),(1412,1502),(1744,1520),(2118,1544),(2546,1572),(3012,1602),(3540,1626)]
print('120 far');  P=[gnd('tour:120',*p) for p in far]
for a,b in zip(P,P[1:]+[P[-1]]): print(a.round(2),round(float(np.linalg.norm(b-a)),2))
near=[((254,2086),(258,1584)),((1112,2150),(1110,1636))]
for f,t in near: g=gnd('tour:120',*f); print('near',g.round(2),'h',htop('tour:120',g,*t)-g[2])
g=gnd('tour:120',3540,1626); print('h far', htop('tour:120',g,3540,1394)-g[2])
g=gnd('tour:120',1112,1484); print('h far', htop('tour:120',g,1112,1310)-g[2])
print('100')
far=[(124,1452),(248,1470),(384,1488),(540,1504),(712,1520),(906,1540),(1134,1560),(1398,1582),(2026,1632),(2408,1662),(2842,1704)]; P=[gnd('tour:100',*p) for p in far]
for a,b in zip(P,P[1:]+[P[-1]]): print(a.round(2),round(float(np.linalg.norm(b-a)),2))
for f,t in [((188,1996),(200,1608)),((740,2160),(742,1688))]: g=gnd('tour:100',*f); print('near',g.round(2),'h',htop('tour:100',g,*t)-g[2])
g=gnd('tour:100',2408,1662); print('h', htop('tour:100',g,2408,1480)-g[2])
