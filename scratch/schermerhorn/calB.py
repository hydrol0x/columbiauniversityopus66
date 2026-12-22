from cal import *
from calA import A
Z=[47.6]+list(A.p[9:])
P=[(SW,0,1288,2968),(SE1,0,2611,2941),(SW2,0,4005,2912),(SE2,0,4547,2901),
   (SW,1,1253,1387),(SE1,1,2585,1665),(NW,1,594,1879),(SW2,1,3986,1946),(SE2,1,4528,2055),
   (SW,2,1251,1076),(SE1,2,2574,1408),(NW,2,593,1659),(SW2,2,3983,1753),(SE2,2,4519,1885)]
p0=[[x,y,48.,math.atan2(80-y,80-x),b,0,f,2589,2030] for x in (35,40) for y in (30,35) for b in (.05,) for f in (4000,5000)]
Bc=Cam(P,(5178,4061),p0,0,Z)
if __name__=='__main__':
    print('cost',Bc.cost,Bc.p.round(3)); print('yaw,pitch,roll',np.degrees(Bc.p[3:6]).round(2)); print(Bc.res(Bc.p,True).round(1).tolist())
