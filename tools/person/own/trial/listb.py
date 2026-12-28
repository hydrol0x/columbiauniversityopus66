import math
D='/work/face/engine/data2/'; out=[]
def one(name,w,light,dist,yaw=0,fov=24,h=1.62,extra='',body='idle .2 summer',up=0.):
    a=math.radians(-90+yaw); x,y=dist*math.cos(a),-80+dist*math.sin(a)
    out.extend(['person off','person 0 -80 -90 '+body,('own %s%s.own '%(D,w))+extra,'%s %s %.3f %.3f %.3f %.1f %.1f %g'%(name,light,x,y,h,90+yaw,up,fov)])
for w in ('tobin','samira','kwame'): one(w+'_front',w,'overcast',1.25); one(w+'_side',w,'overcast',1.25,55)
one('broad_front','broad','overcast',1.25); one('broad_side','broad','overcast',1.25,55); one('mix_front','mix','overcast',1.25)
one('tobin_sun','tobin','clear',1.25,25); one('kwame_sun','kwame','clear',1.25,25)
one('shut','jiwon','overcast',1.25,0,14,1.64,'eyeBlinkLeft=1 eyeBlinkRight=1'); one('open','jiwon','overcast',1.25,0,14,1.62,'jawOpen=.7')
one('tobin_5m','tobin','overcast',5,20,40,1.5); one('tobin_20m','tobin','overcast',20,20,40,1.5)
print('\n'.join(out)+'\n')
