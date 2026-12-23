# ray2.py: like meas.onz for any camera x,y,z,yaw,pitch,fov,roll
import numpy as np,math
def onz2(c,u,v,z0,W=640,H=360):
    a,b,r=math.radians(c[3]),math.radians(c[4]),math.radians(c[6]); F=H/2/math.tan(math.radians(c[5])/2); fw=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); rt=np.array([math.sin(a),-math.cos(a),0]); up=np.cross(rt,fw); R=rt*math.cos(r)+up*math.sin(r); U=up*math.cos(r)-rt*math.sin(r); d=fw+R*(u-W/2)/F-U*(v-H/2)/F; p=np.array(c[:3]); return p+d*(z0-p[2])/d[2]
def onx2(c,u,v,x0):
    a=onz2(c,u,v,c[2]-1); p=np.array(c[:3]); d=a-p; return p+d*(x0-p[0])/d[0]
