from gp import *
k=dict(sc=1.9,ox=0,oy=0)
print('pier base R',G(1040,330,425,42.75,**k),'pier L',G(1040,278,435,42.75,**k))
for n,u,v in [('glass bottom corner',325,350),('glass top corner',320,165),('cap top corner',318,140),('cap top left',5,95),('glass top left',5,122),('glass bottom left',5,405),('base bottom?',275,440),('pier top',327,347)]: print(n,VX(1040,u,v,148.7,**k),VX(1040,u,v,149.4,**k))
