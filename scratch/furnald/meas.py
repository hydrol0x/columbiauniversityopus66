# meas.py: cast rays of picture points on planes of the solved survey
import json,numpy as np,math,sys
J=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/furnald/ba.json')); W,H=640,360; F=H/2/math.tan(math.radians(55.5)/2)
def cam(f): c=J['cams'][str(f)]; a,b,r=map(math.radians,(c[3],c[4],c[6])); fw=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(fw,u0); s/=np.linalg.norm(s); return np.array(c[:3]),np.stack([s,-np.cross(s,fw),fw])
def ray(f,u,v): p,B=cam(f); return p,np.array([(u-W/2)/F,(v-H/2)/F,1])@B
g=dict(zip('yN yNs ySn ySs xE xR xP proj zt zb'.split(),J['x'][-10:])); SL=.0065
def onx(f,u,v,x0): p,d=ray(f,u,v); t=((x0+SL*(p[1]+166))-p[0])/(d[0]-SL*d[1]); q=p+d*t; return q   # wall facing east at x0 (with the building's skew)
def ony(f,u,v,y0): p,d=ray(f,u,v); return p+d*(y0-p[1])/d[1]
def onz(f,u,v,z0): p,d=ray(f,u,v); return p+d*(z0-p[2])/d[2]
