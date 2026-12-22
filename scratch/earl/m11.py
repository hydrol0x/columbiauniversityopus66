from ph3 import *
import m4 as M
p=np.load('ph3.npy'); c=Cam(p); M.p=p; M.c=c
for n,v in (('step top',1455),('top',1483),('sima bot',1496),('corona bot',1512),('bed',1527),('band',1557),('band bot',1580)): print('attic E',n,round(c.on(0,-77.6,2800,v)[2],2))
for n,u,v in (('dark band bottom',2800,1213),('dark band top',2800,1197),('dark2 top',2800,1187),('roll bottom',2800,1172),('roll top',2800,1158),('ribs',2650,1160)):
    print(n,[ (r,M.oncyl(u,v,r)) for r in (7.8,7.2,6.6,6.2,5.6)])
