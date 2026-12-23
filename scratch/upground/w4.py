import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/upground')
from df import *
def hit(f,s,U,V,z): c,d=dray(f,s,U,V); t=(z-c[2])/d[2]; return round(float(c[0]+d[0]*t),2),round(float(c[1]+d[1]*t),2)
def cc(cx,cy,w): h=w*.5625; return lambda a,b:(cx-w/2+a*w/960,cy-h/2+b*w/960)
a=cc(1050,1550,1100); b=cc(600,1700,1100)
for n,p,z in [('oval N c',(280,418),46.9),('oval S c',(262,247),46.9),('well c',(268,326),46.9),('N lantern foot',(668,330),46.6),('S lantern foot',(570,110),46.6),('bush by NL',(745,340),47),('N hedge end',(490,430),46.9),('kerb corner N',(552,470),46.2),('S chief block corner',(470,230),46.5)]: print('170',n,hit('drone1','170',*a(*p),z))
for n,p,z in [('oval N c',(365,525),46.9),('oval S c',(370,290),46.9),('well c',(358,415),46.9),('N lantern foot',(868,440),46.6),('S lantern foot',(780,110),46.6)]: print('172',n,hit('drone1','172',*b(*p),z))
