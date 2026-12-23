# ray.py SEC plane(x=..|y=..) u v [u v ...]: where the pixel's ray meets the plane
import json,sys,math,numpy as np
W,H,K1,K2=640,360,-.08,.01
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
P=json.load(open(__import__('os').environ.get('PJ','p.json')))
def ray(sec,u,v):
    c=P[str(sec)];F=H/2/math.tan(math.radians(c[5])/2);d=np.array([(u-W/2)/F,(v-H/2)/F]);x=d.copy()
    for _ in range(8): r2=x@x; x=d/(1+K1*r2+K2*r2*r2)
    return np.array(c[:3]),np.array([x[0],x[1],1])@basis(c[3],c[4],c[6])
def hit(sec,pl,u,v):
    o,d=ray(sec,u,v);a,val=pl.split('=');k='xyz'.index(a);t=(float(val)-o[k])/d[k];return o+d*t
if __name__=='__main__':
    a=sys.argv
    for i in range(3,len(a)-1,2): p=hit(a[1],a[2],eval(a[i]),eval(a[i+1])); print(a[i],a[i+1],np.round(p,2))
