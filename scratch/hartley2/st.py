import ray as R,numpy as np
k=1820/1786
def P(X,Y): return (0+X*k/7, 200+Y*k/7)
def Q(X,Y): b=1820/1760; return (260+X*k/b/8, 220+(Y-1098)*k/b/8)
import sys
fx=float(sys.argv[1]); g=float(sys.argv[2]) # front plane, ground
for s,f,L in (('1528',P,(('landing edge S',(770,420),'z=39.9'),('landing edge N',(235,570),'z=39.9'),('t1 edge S',(925,500),'z=39.74'),('t1 edge N',(365,715),'z=39.74'),('t2 S',(1060,575),'z=39.58'),('t2 N',(385,935),'z=39.58'),('slab S',(1205,625),'z=39.43'),('slab N',(700,1040),'z=39.43'),
 ('block foot N',(1155,625),f'z={g+.05}'),('block foot S',(1305,540),f'z={g+.05}'),('slab end S',(1320,540),f'z={g}'),('block top N',(1150,405),f'x={fx}'),('block top S',(1305,350),f'x={fx}'),('cap N front',(1120,385),f'x={fx+.07}'),('cap top N',(1120,350),f'x={fx+.07}'),('plinth line',(1000,85),'x=98.36'),('winsill',(700,85),'x=98.31'),('holder foot',(320,410),'z=39.9'))),
 ('1524',Q,(('blk foot N',(1035,1965),f'z={g}'),('blk foot S',(1140,1880),f'z={g}'),('blk foot back',(805,1920),f'z={g}'),('blk top N',(1010,1685),f'x={fx}'),('blk top S',(1130,1630),f'x={fx}'),('cap top N',(1010,1655),f'x={fx+.07}'),('blk top back',(650,1650),'z=39.8'),('ledge top front',(830,1775),'z=39.8'),('ledge top back',(640,1740),'z=39.8'),('ledge foot',(510,2060),f'z={g}'),('ledge foot2',(790,1920),f'z={g}'),('ledge front topfar',(80,2050),'z=39.8'),('blk2 top N',(1380,1540),f'x={fx}'),('blk2 foot',(1385,1700),f'z={g+.05}'),('slab N',(1165,1810),f'z={g+.05}'),('slab S',(1450,1690),f'z={g+.05}'),('landing N',(1130,1595),'z=39.9'),('railtop S',(800,1340),'x=97.5'),('railtop N',(0,1530),'x=97.5'),('rail bot S',(800,1580),'x=97.5'),('rail bot N',(0,1915),'x=97.5'),('rail foot',(585,1735),'x=97.5')))):
    for n,xy,pl in L: print(s,n,pl,np.round(R.hit(s,pl,*f(*xy)),2))
import numpy as np
G=np.load('../furnald/gnd.npy')
for x,y in ((95.6,-216.3),(95.6,-213.5),(94.5,-216.3),(95.6,-219),(94.5,-213),(95.5,-166),(95.5,-163),(95.5,-169),(94.5,-166)):
    q=(abs(G[:,0]-x)<.6)&(abs(G[:,1]-y)<.6); print(x,y,np.round(np.percentile(G[q,2],[10,40,90]),2),q.sum())
