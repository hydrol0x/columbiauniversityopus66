from fit4 import *
import json
F4P=json.load(open('fit4.json'))
def ray(s,u,w):
    c=F4P.get(str(s)) or PT[str(s)]; d=np.array([(u-1920)/F4,(w-1080)/F4,1.])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d
def onx(s,u,w,X): o,d=ray(s,u,w); t=(X-o[0])/d[0]; return (o+d*t).round(2).tolist()
def onz(s,u,w,Z): o,d=ray(s,u,w); t=(Z-o[2])/d[2]; return (o+d*t).round(2).tolist()
def lineNS(s,p,q):   # a level line running north-south through two pixels: its x and z
    o,a=ray(s,*p); _,b=ray(s,*q); # x-ox = t*a0, z-oz = t*a2 ; same x and z: a2/a0 = (z-oz)/(x-ox) must agree -> only the ratio
    return (a[2]/a[0],b[2]/b[0])
