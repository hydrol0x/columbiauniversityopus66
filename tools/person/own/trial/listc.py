import math
D='/work/face/engine/data2/'; out=[]
def one(name,w,light,dist,yaw=0,fov=28,h=1.52,extra='',body='idle .2 summer',up=0.):
    a=math.radians(-90+yaw); x,y=dist*math.cos(a),-80+dist*math.sin(a)
    out.extend(['person off','person 0 -80 -90 '+body,('own %s%s.own '%(D,w))+extra,'%s %s %.3f %.3f %.3f %.1f %.1f %g'%(name,light,x,y,h,90+yaw,up,fov)])
for b,o,w in ((1,'summer','kwame'),(2,'autumn','samira'),(3,'summer','jiwon'),(4,'winter','kwame'),(5,'summer','broad'),(6,'autumn','rosa'),(7,'summer','tobin')):
    one('b%d_a'%b,w,'overcast',1.25,20,body='idle .2 %s%d'%(o,b)); one('b%d_b'%b,w,'overcast',1.25,120,body='idle .2 %s%d'%(o,b))
one('front','tobin','overcast',1.1,-32,18,1.63); one('front_jiwon','jiwon','overcast',1.1,-32,18,1.62)
print('\n'.join(out)+'\n')
