from ov import *
import tri
import json as _j
H={'k42':('kid',2642,0,0,1/.6786),'k46':('kid',2646,0,0,1/.7308),'t84':('tour',1984,0,0,2.0211),'t94':('tour',1994,0,0,1/.5278),'t00':('tour',2000,0,0,2.0211),'t86':('tour',1986,1000,0,1.4947),'t68':('tour',1968,300,0,1.3684),'t60':('tour',1960,1100,100,1/1.2667),'t62':('tour',1962,2400,300,1/1.3194),'d':('drone2',566,1380,950,1/1.9)}
def ob(k,X,Y): f,s,u,w,a=H[k]; return (f,s,u+X*a,w+Y*a)
def T(n,**k): print(n,*tri.tri([ob(a,*q) for a,q in k.items()]))
def P(n,k,X,Y,ax=1,val=-201.4): print(n,k,on(*ob(k,X,Y),ax,val))
if __name__=='__main__':
    T('leg top R',k42=(848,872),k46=(148,890)); T('pier top',k42=(1135,1025),k46=(870,1115)); T('mast1',k42=(990,600),d=(622,1650))
    for X,Y in ((0,935),(620,955),(880,968),(1450,985),(1900,995)): P('front rail',"k42",X,Y,1,-199.25)
    for X,Y in ((320,1032),(820,1040),(1250,1042),(1700,1043)): P('front rail',"k46",X,Y,1,-199.25)
    for X in (1200,): P('front rail end','t84',1200,772,1,-199.25)
    for X,Y in ((100,1395),(700,1423),(1100,1435),(1500,1452),(1890,1463)): P('front rail','t84' if X<0 else 't62',X,Y,1,-199.25)
    for X,Y in ((20,695),(500,725),(900,755)): P('front rail','t84',X,Y,1,-199.25)
    # glass bottom line and kerb
    for X,Y in ((1335,985),(1000,966),(700,952),(415,938),(50,922)): P('glass foot','t84',X,Y,1,YG:=-196.27)
    for X,Y in ((1335,1000),(1000,980),(700,966),(415,953)): P('kerb foot','t84',X,Y,1,-196.2)
    for X,Y in ((50,1330),(800,1245),(1450,1175),(1890,1105)): P('glass foot','k42',X,Y,1,-196.27)
    for X,Y in ((50,1390),(800,1285),(1450,1200),(1890,1125)): P('kerb foot','k42',X,Y,1,-196.2)
    for X,Y in ((900,1400),(1300,1310),(1880,1215)): P('glass foot','k46',X,Y,1,-196.27)
    # stair in the plane of its near stringer
    for y in (-199.,-200.,-201.): 
        for X,Y in ((60,1165),(740,835),(880,835),(1130,710)): P(f'stair y{y}','k42',X,Y,1,y)
    # ramp1 inner edge and end
    for X,Y in ((850,320),(1390,415)):
        f,s,u,w=ob('t94',X,Y); p,r=ray(f,s,u,w); t_=(41.8+.06*(p[0]+99.3)-p[2])/(r[2]-.06*r[0]); print('ramp1 inner bottom',np.round(p+r*t_,2))
    P('ramp1 W end','t94',1600,268,1,-197.25); P('ramp1 W end','t84',1250,462,1,-197.25); P('ramp1 W end','t86',1560,1280,1,-197.25)
    P('ramp2 W end','t86',1335,655,1,-197.25); P('ramp3 W end','t86',1200,260,1,-197.25)
