from g import *
XE,YS,XW,YN,XG,YG,YH,XC=-98.0,139.63,-117.9,199.51,-97.37,138.73,172.76,-104.97
TR=[59.7,62.55,65.35,68.2,71.05,73.9,76.75,79.6,82.4,85.2,88.05,90.9,93.8,96.6,99.0]
Lc=[((XG,YG+(YH-YG)*k/21,59),(XG,YG+(YH-YG)*k/21,99),Y,'') for k in range(22)]+[((XC+(XG-XC)*k/5,YG,59),(XC+(XG-XC)*k/5,YG,99),Y,'') for k in range(6)]
Lr=[((XG,YG,z),(XG,YH,z),R,f'{z:.2f}') for z in TR]+[((XC,YG,z),(XG,YG,z),R,'') for z in TR]
lines('q1.jpg','drone1:184',800,700,1300,1300,Lc+Lr,1.4)
lines('q2.jpg','drone2:108',3200,480,300,450,Lc+Lr,4)
lines('q3.jpg','feb21:576',1700,1000,1600,1900,Lc+Lr,1.1)
