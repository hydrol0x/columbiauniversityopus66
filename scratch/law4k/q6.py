from cal import *
k=3840/1817
p=lambda u,v:('tour:1092',u*k,v*k)
for z in (49.7,50.0,50.3): print('trough top corner z',z,on(*p(1184,592),'z',z),'W top edge far right',on(*p(1700,570),'z',z))
print('trough bottom W edge', on(*p(1212,705),'z',49.0), on(*p(1700,740),'z',49.0))
print('pier foot/edges at top of ivy', [on(*p(u,565),'z',50.35) for u in (1318,1395)])
for x in (161.9,162.3,162.6,163.,163.6): print('pier edges x',x,on(*p(1310,280),'x',x),on(*p(1395,280),'x',x), 'glass head', on(*p(1500,215),'x',x))
print('band joint', on(*p(1212,672),'x',161.7),on(*p(1212,705),'x',161.7),on(*p(1212,600),'x',161.7))
print('basement glazing foot', on(*p(1335,785),'z',48.4), on(*p(1700,825),'z',48.4))
