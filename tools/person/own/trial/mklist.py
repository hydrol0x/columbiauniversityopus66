import sys
W=['tobin','samira','jiwon','kwame','rosa','arjun']; out=[]
mode=sys.argv[1]; cmd='own %s/data/%%s.own'%'/work/face/engine' if mode=='own' else 'face %s'
who=sys.argv[2].split(',') if len(sys.argv)>2 else W
import math
def one(name,w,light,dist,yaw=0,fov=30,h=1.62,extra='',body='summer',up=0.):
    a=math.radians(-90+yaw); x,y=0+dist*math.cos(a),-80+dist*math.sin(a); out.append('person off'); out.append('person 0 -80 -90 idle .2 %s'%body); out.append((cmd%w)+' '+extra); out.append('%s %s %.3f %.3f %.3f %.1f %.1f %g'%(name,light,x,y,h,90+yaw,up,fov))
L={'over':'overcast','gold':'golden','clear':'clear'}
for w in who:
    one(w+'_front',w,'overcast',1.25,0,24); one(w+'_side',w,'overcast',1.25,55,24)
for w in who: one(w+'_sun',w,'clear',1.25,25,24)
for w in who[:3]: one(w+'_5m',w,'overcast',5,20,40,1.5); one(w+'_20m',w,'overcast',20,20,40,1.5)
out.append(''); print('\n'.join(out))
