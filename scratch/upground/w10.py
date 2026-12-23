from w8 import *
import math
def C1(cx,cy,w,x0=0,y0=0): h=w*.5625; return lambda x,y:(cx-w/2+(x-x0)*w/960,cy-h/2+(y-y0)*w/960)
q={'346':C1(500,1300,1500),'344':C1(1000,1300,1500,960,0),'342':C1(1300,1400,1300,0,540)}
O=(-41.5,-46.3)
for t,items in {'342':[('bench',470,915,850),('die1',553,835,800),('die2',563,826,735),('torus',570,817,700),('tor2',612,775,608),('coll',638,748,545)],'346':[('bench',22,747,490),('die1',173,630,420),('die2',188,618,315),('torus',210,608,260),('tor2',282,541,122),('coll',318,510,20)],'344':[('die1',1645,2020,370),('torus',1668,1925,262),('tor2',1710,1882,163),('coll',1735,1862,95),('pole',1762,1843,50)]}.items():
    c=cam('feb21',t); print(t,np.round(c,2),'dist',math.hypot(O[0]-c[0],O[1]-c[1]))
    dist=math.hypot(O[0]-c[0],O[1]-c[1])
    for n,a,b,y in items:
        _,d1=dray('feb21',t,*q[t](a,y)); _,d2=dray('feb21',t,*q[t](b,y)); az=lambda d:math.degrees(math.atan2(d[1],d[0])); w=abs((az(d1)-az(d2)+180)%360-180); el=math.degrees(math.atan2(d1[2],math.hypot(d1[0],d1[1]))); print('  ',n,'az %.2f..%.2f mid %.2f want %.2f'%(az(d1),az(d2),(az(d1)+az(d2))/2,math.degrees(math.atan2(O[1]-c[1],O[0]-c[0]))),'width',round(2*dist*math.sin(math.radians(w/2)),3))
    for n,y in ([('bench snow',850),('die1 bot',850),('die1 top',757),('die2 top',718),('torus eq',700),('lip',678),('tor2 eq',608),('tor2 bot',625),('ring',640)] if t=='342' else [('die1 bot',492),('die1 top',350),('die2 top',290),('torus eq',260),('lip',228),('concave bot',222),('concave top',178),('ring',160),('tor2 bot',148),('tor2 eq',122),('tor2 top',95),('neck',70),('coll bot',50),('coll top',2)] if t=='346' else [('coll top',80),('coll bot',110),('die2 top',282),('die1 top',323),('die1 bot',425)]):
        x={'342':690,'346':400,'344':1790}[t]; _,d=dray('feb21',t,*q[t](x,y)); print('  z',n,round(c[2]+(dist-.8)*d[2]/math.hypot(d[0],d[1]),3))
