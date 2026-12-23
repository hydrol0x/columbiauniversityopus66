from ac import *
def F(t,x,y,col,row): return ray(t,FULL,x-908.5*col,y-511*row)
def at(n,r,z): print(n,onz(r,z))
C=46.85
for n,x,y in [('NW bench L front foot',157,1002),('NW bench R front foot',262,998),('NE bench L',376,1012-20),('NW planter SE corner wall foot',145,970+10),('NW planter arm SE corner',322,960),('band N',345,945),('band S',345,953)]: at('848 '+n,F(848,x,y,0,1),C)
for n,x,y in [('NW arm? wall foot',340,328),('bench SW L',90,330),('bench SW R',184,316),('SW N block foot L',190,315),('SW N block foot R',345,318),('table SW',398,320),('band S edge W end',452,294),('band edge near',185,500),('curb lantern',470,293),('table NW',750,325),('planter NW wall L',680,300),('NW wall R',800,328),('white band N W end',650,295)]: at('844 '+n,F(844,x,y,0,0),C)
for n,x,y in [('SE arm passage corner',385,1470),('SW arm corner',95,1525),('band S',250,1470),('band N',250,1452)]: at('856 '+n,F(856,x,y,0,2),C)
