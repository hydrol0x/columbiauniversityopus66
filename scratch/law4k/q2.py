from cal import *
t5=lambda a,b:('tour:1092',2550+a/1.3178,b/1.3178); t7=lambda a,b:('tour:1088',2700+a/1.4035,b/1.4035)
# where the mullion meets the fin (at glass plane) -- z as a function of the plane x
for xg in (162.2,162.4,162.6,162.8,163.0,163.2):
    print(xg,'mullion 1092',on(*t5(975,165),'x',xg),on(*t5(340,400),'x',xg),'1088',on(*t7(1440,265),'x',xg),on(*t7(645,575),'x',xg))
    print('   spandrel bottom 1092',on(*t5(1020,535),'x',xg),on(*t5(360,730),'x',xg),'1088',on(*t7(1490,640),'x',xg),on(*t7(680,885),'x',xg))
print('fin foot front corner 1092', on(*t5(640,635),'x',161.9), on(*t5(585,655),'x',161.9),on(*t5(1092,505),'x',161.9),on(*t5(1028,520),'x',161.9))
print('fin foot 1088', on(*t7(1105,757),'x',161.9),on(*t7(1050,772),'x',161.9),on(*t7(730,868),'x',161.9),on(*t7(680,885),'x',161.9))
print('back of foot N side', on(*t5(745,695),'y',-26.55),on(*t5(1170,560),'y',-27.8),on(*t7(1200,797),'y',-37.6))
