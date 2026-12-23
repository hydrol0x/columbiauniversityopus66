import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from ln import *
C={}
for t in (428,430,432,434,436,446):
    c=cam('tour',t); C[t]=np.array([*c[:5],c[6]],float); print(t,C[t].round(2))
z=46.2
def go(t,name,uv,zz=z): print(t,name,onz(C[t],uv,zz))
print('pedestal foot corners expected x -50.215/-47.165 y 60.84/61.96')
go(428,'near',(1810,1832)); go(428,'far',(1332,1634)); go(430,'left',(1080,1888)); 
for t,L in {428:[('A leg1',(916,1528),z),('A leg2',(1242,1506),z),('A seat L',(802,1412),z+.45),('A seat R',(1336,1388),z+.45),('B1',(360,1452),z+.45),('B2',(582,1448),z+.45),('B3',(660,1550),z+.45),('B4',(364,1572),z+.45),('C1',(378,1724),z+.45),('C2',(796,1684),z+.45),('C3',(1210,2160),z+.45),('slab hedge a',(220,1544),z),('slab hedge b',(0,1960),z),('strip far',(660,1532),z),('strip far2',(1330,1490),z),('potrim L',(326,1396),z+.75),('potrim R',(558,1396),z+.75)],
 430:[('pot rim L',(20,1490),z+.75),('pot rim R',(324,1490),z+.75),('pot base',(236,1682),z),('A leg',(776,1664),z),('A seat',(644,1518),z+.45),('strip',(260,1664),z),('strip2',(1000,1636),z),('B seat r',(226,1656),z+.45),('B leg',(190,1716),z)],
 432:[('pot rim L',(637,1925),z+.75),('pot rim R',(913,1925),z+.75),('pot base L',(690,2100),z),('pot base R',(873,2100),z),('bench seat corner',(720,2018),z+.45),('band1 top',(2283,2030),z),('band1 far',(3790,1935),z),('band1 bot',(2300,2058),z),('band2 top',(2316,2100),z),('band2 bot',(2340,2130),z),('band2 far top',(3790,1965),z),('band2 far bot',(3790,2003),z)],
 434:[('pot2 rim L',(3130,2060),z+.75),('pot2 rim R',(3464,2060),z+.75),('bench far L',(2760,2010),z+.45),('bench far R',(3030,2010),z+.45)]}.items():
    for n,uv,zz in L: go(t,n,uv,zz)
