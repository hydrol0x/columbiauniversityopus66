from cam import *
c=[-123.15,-9.05,42.24,-4.26,18.12,55.5,1.12]
def X(u,v,x=-118.3): p=onx(u/3,v/3,c,x); return round(float(p[1]),2),round(float(p[2]),2)
def Y(u,v,y): p=ony(u/3,v/3,c,y); return round(float(p[0]),2),round(float(p[2]),2)
for n,u,v in [('tip',958,480),('toprail',958,562),('tip L',100,455),('rail L',100,540),('bot L',10,1078),('tip R',1540,520),('rail R',1540,580),('endpost',1838,510),('p1',958,480),('p2',990,480),('p3',862,480),('postL',137,770),('postM',1388,760)]: print(n,X(u,v))
print('lawn at x=-112..: crest line v~735 at u 860')
for x in (-114,-112,-110,-108,-106,-104): print(x,X(860,735,x),X(400,735,x),X(1150,760,x))
print('podium N wall y=-14.35'); 
for n,u,v in [('coping bot E',1165,690),('coping bot',1500,570),('coping bot W',1900,395),('coping top',1900,270),('lawnE',1165,755),('lawn',1300,830),('lawn',1430,895),('lawn',1520,930),('lawn',1700,1005),('ledge',1600,960)]: print(n,Y(u,v,-14.35))
print('steps cheek, y=-1'); 
for n,u,v in [('top a',0,800),('b',200,770),('c',350,715),('d',420,700),('lawnline',200,820),('l2',350,770)]: print(n,Y(u,v,-1.0))
print('--- earl base x=-99.7')
for n,u,v in [('door foot',415,712),('lamp',500,625),('base top',640,560),('win bot',580,690),('win top',580,628),('white band top',700,700),('white band bot',700,728),('beyond',980,745)]: print(n,X(u,v,-99.7),X(u,v,-104.3))
