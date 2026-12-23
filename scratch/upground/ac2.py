from ac import *
ew=lambda y: 46.1+max(0,.21*(1-abs(y-40.3)/17.0))
def foot(r):
    z=46.2
    for _ in range(6): q=onz(r,z); z=ew(q[1])
    return q+[round(z,2)]
def up(r,q):   # height of the ray over the ground point q (nearest approach in plan)
    o,d=r; h=np.hypot(d[0],d[1]); t=((q[0]-o[0])*d[0]+(q[1]-o[1])*d[1])/h/h; return round(float(o[2]+d[2]*t),2)
A=(2300,1500,2700); B=(2100,1400,2000)
f=foot(ray(832,A,335,345)); print('832 low wall far end',f,'top',up(ray(832,A,335,308),f)); f2=foot(ray(832,A,322,318)); print('high wall near end',f2,'top',up(ray(832,A,335,262),f2))
f=foot(ray(832,A,520,508)); print('low wall bottom at frame',f)
f=foot(ray(832,A,240,257)); print('high wall S end',f,'top',up(ray(832,A,240,191),f)); f=foot(ray(832,A,191,222)); print('SE planter NE',f,'top',up(ray(832,A,191,183),f))
f=foot(ray(840,B,357,380)); print('840 SE NE corner',f,'top',up(ray(840,B,357,210),f), 'soil/coping course',up(ray(840,B,357,222),f))
f=foot(ray(840,B,246,266)); print('840 E face far end',f,'top',up(ray(840,B,246,181),f))
f=foot(ray(840,B,212,233)); print('low part/bed far',f,'top',up(ray(840,B,212,222),f)); f=foot(ray(840,B,247,262)); print('low bed near',f,'top',up(ray(840,B,240,235),f))
f=foot(ray(840,B,530,410)); print('rail S foot',f,'top',up(ray(840,B,530,228),f)); g=foot(ray(840,B,790,510)); print('rail N foot',g,'top',up(ray(840,B,790,290),g))
f=foot(ray(840,B,545,395)); print('first riser S end',f,'top',up(ray(840,B,545,368),f)); 
for n,x,y in [('band N edge',300,405),('band S edge',340,384),('band2 N',130,280),('band2 S',130,268),('N face bottom W',525,365)]: print(n,foot(ray(840,B,x,y)))
f=foot(ray(836,FULL,500,408)); print('836 NE SE corner',f,'top',up(ray(836,FULL,500,320),f)); f=foot(ray(836,FULL,640,508)); print('836 wall near',f)
print('836 lamps',foot(ray(836,FULL,331,325)),foot(ray(836,FULL,325,340)),'832 lamp',foot(ray(832,A,15,355)))
