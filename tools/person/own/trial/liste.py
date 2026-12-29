import math
D='/work/face/engine/data2/'; out=[]
def one(name,w,light,dist,yaw=0,fov=26,h=1.58,extra='',body='idle .2 summer',up=0.):
    a=math.radians(-90+yaw); x,y=dist*math.cos(a),-80+dist*math.sin(a)
    out.extend(['person off','person 0 -80 -90 '+body,('own %s%s.own '%(D,w))+extra,'%s %s %.3f %.3f %.3f %.1f %.1f %g'%(name,light,x,y,h,90+yaw,up,fov)])
# hair of the bodies (body, which) on new heads: 1 afro, braids; 2 long, tail; 3 bob, tail; 4 afro, short; 5 short, afro; 6 short, short; 7 short, short
for w,b,s in (('broad',2,0),('broad',3,0),('tobin',6,0),('kwame',1,0),('samira',2,1),('kwame',1,1)):
    one('h_%s_%d%d'%(w,b,s),w,'overcast',1.25,-32,26,1.58,'hair:%d,%d'%(b,s)); one('h_%s_%d%d_side'%(w,b,s),w,'overcast',1.25,40,26,1.58,'hair:%d,%d'%(b,s))
one('h_sun','broad','clear',1.25,-10,26,1.58,'hair:2,0'); one('h_5m','broad','overcast',5,20,40,1.5,'hair:2,0')
print('\n'.join(out)+'\n')
