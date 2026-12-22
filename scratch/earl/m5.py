from ph3 import *
import m4 as M
p=np.load('../lewisohn/ph.npy'); c=Cam(p,2048.); M.p=p; M.c=c
print('cam az from dome',math.degrees(math.atan2(p[1]-C[1],p[0]-C[0])), 'axis u',c.proj([(*C,79.5)]))
for r in (7.7,7.9,8.1):
    print(r,[M.oncyl(2380+x/4,1350+y/4,r) for x,y in ((348,804),(507,808),(637,820),(725,825),(410,800),(465,800),(560,810),(610,815),(680,820),(710,820))], M.rad(2572.5),M.rad(2577))
