import numpy as np
from scipy.optimize import least_squares
from cal import pj,B
zf=47.70; X0=86.78
def solve(P,p0,f=342.):
    P=[(np.array(a,float),np.array(b,float)) for a,b in P]
    def res(q): 
        p=list(q[:6])+[q[6],320,180]; return np.r_[np.concatenate([pj(p,a)[0]-b for a,b in P]),(q[6]-f)/6]
    best=None
    for yaw in (50,65,80,95,110):
      for x in (82,86,90):
        for yy in (64,68):
          q0=[x,yy,47.9,np.radians(yaw),.1,0,f]; r=least_squares(res,q0,x_scale=[1,1,1,.1,.1,.1,30],bounds=([60,40,46.8,-7,-1.2,-.5,250],[120,73,50.5,7,1.4,.5,450]),max_nfev=200)
          if best is None or r.cost<best.cost: best=r
    r=least_squares(res,best.x,loss='soft_l1',f_scale=1.5,x_scale=[1,1,1,.05,.05,.05,30]); p=list(r.x[:6])+[r.x[6],320,180]
    for a,b in P: print(np.round(a,2),b.round(1),(pj(p,a)[0]-b).round(1))
    print('cam',np.round(r.x,3)); return p
class C:
    def __init__(s,p): s.p=p
    def ray(s,u,v): p=s.p; d=np.array([(u-p[7])/p[6],(v-p[8])/p[6],1.])@B(p[3],p[4],p[5]); return np.array(p[:3]),d
    def z(s,u,v,z): o,d=s.ray(u,v); return (o+d*((z-o[2])/d[2])).round(2)
    def y(s,u,v,y): o,d=s.ray(u,v); return (o+d*((y-o[1])/d[1])).round(2)
e=lambda u,v:(u/3.4,v/3.4+100)
Y=75.90
P816=[((X0+5.43,Y-.05,zf+4.45),e(1195,93)),((X0+3.43,Y-.05,zf+4.45),e(1018,62)),((X0+3.14,Y-.1,zf+4.17),e(985,93)),((X0+5.66,Y-.1,zf+4.17),e(1220,130)),
((X0+3.635,Y,zf+3.69),e(1030,150)),((X0+5.165,Y,zf+3.69),e(1160,160)),((X0+5.66,Y-.1,zf),e(1218,525)),
((X0+7.30,Y,zf+.63),e(1345,468)),((X0+7.30,Y,zf+4.7),e(1345,120)),((X0-1.28,Y-.35,46.78),e(430,632)),((X0+1.28,Y-.35,46.78),e(745,635)),((X0+6.55,73.7,zf+.5),e(1255,480)),((X0+8.05,73.7,zf+.5),e(1457,480))]
if __name__=='__main__':
    p=solve(P816,(85,68,47.9,np.radians(75),0.05,0)); c=C(p)
    for n,u,v,z in (('step1 R',1143,765,46.28),('step1 topR',1143,750,46.45),('step2 R bottom',1040,738,46.45),('step3 R bot',940,694,46.62),('step2 L bottom',78,768,46.45),('step3 L bot',210,718,46.62),('floor line?',855,680,46.78),
      ('railpost L foot',870,668,46.78),('rail front foot',848,650,46.78),('rail end foot~',1290,690,46.45),('black post foot',820,650,46.78),('lamp foot',1112,648,46.6),('bin1',1343,735,46.28),('bin2',1427,722,46.28),('bin3',1517,712,46.28),('W rail post',262,685,46.62),('W bin',100,665,46.78),('W stub',190,668,46.78),('ramp wall foot L',945,694,46.62),('ramp far',1300,712,46.28)): print(n,c.z(*e(u,v),z))
    print('block', [(y,c.y(*e(1255,480),y)[[0,2]],c.y(*e(1457,480),y)[[0,2]],c.y(*e(1262,470),y)[[0,2]]) for y in (73.7,74.2,74.7,75.2,75.5)])
    print('lampglobe',c.y(*e(1120,287),75.1),'cap',c.y(*e(1118,320),75.1),'postbase top',c.y(*e(1112,560),75.1),'globe r',3.4 and 23/3.4/p[6]*11)
    print('rail top L',c.y(*e(870,545),73.48),c.y(*e(848,540),74.23),'mid',c.y(*e(880,585),73.48),'R',c.y(*e(1550,595),73.48), c.y(*e(1300,605),73.48),'post tall',c.y(*e(825,515),74.26))
    for n,u,v in (('door head',620,322),('transom low',620,300),('transom mid bar',620,137),('transom top',620,20),('door glass top',670,362),('door glass bot',670,508),('kick top',670,600),('kick bot',670,632),('leaf gap',600,500),('glass L leaf l',492,440),('glass L leaf r',590,440),('glass R leaf l',632,440),('glass R leaf r',728,440),('jamb L',455,450),('jamb R',760,450),('mull',628,220),('tr l',508,220),('tr r',742,220)): print(n,(c.y(*e(u,v),75.6)-[X0,0,46.78])[[0,2]].round(2))
