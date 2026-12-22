from cal import *
P=[(SW,0,1867,2566),(SE1,0,2806,2553),(NW,0,927,2573),(SW2,0,3773,2540),(SE2,0,4137,2535),
   (SW,1,1859,1225),(SE1,1,2792,1479),(NW,1,930,1587),(SW2,1,3756,1739),(SE2,1,4117,1836),
   (SW,2,1859,962),(SE1,2,2785,1270),(NW,2,934,1391),(SW2,2,3753,1581),(SE2,2,4110,1696)]
p0=[[x,y,48.,math.atan2(80-y,80-x),b,0,f,2519,2013,62.5,66.] for x in (25,30) for y in (30,40) for b in (.05,) for f in (4000,5000)]
A=Cam(P,(5038,4027),p0,2,[47.6])
if __name__=='__main__':
    print('cost',A.cost,A.p.round(3)); print('yaw,pitch,roll',np.degrees(A.p[3:6]).round(2)); print(A.res(A.p,True).round(1).tolist())
