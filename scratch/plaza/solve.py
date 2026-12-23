import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, numpy as np, video_match as v
from scipy.optimize import least_squares
F.view('tour:1224'); F.size(3840,2160); c0=np.array(F.cam('tour','1224'),float); print(c0)
def proj(c,p):
    B=v.basis(c[3],c[4],c[6]); d=np.asarray(p)-c[:3]; q=B@d; f=v.focal(c[5]); return np.array([v.W/2+f*q[0]/q[2],v.H/2+f*q[1]/q[2]])
def ray(c,U,V):
    d=np.array([(U-v.W/2)/v.focal(c[5]),(V-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return d
# world points (lidar) and pixels in tour:1224 : pedestal corners at floor/top, step edges
Zf=46.75
obs=[('2ne',2382,1632),('2nw',2752,1580),('2se',2100,1548),('1ne',3205,1528),('1nw',3402,1500),('1se',2825,1488)]
def pts(q):
    h,x1,x2,yc=q; return {'2ne':(x2+h,yc+h,Zf),'2nw':(x2-h,yc+h,Zf),'2se':(x2+h,yc-h,Zf),'1ne':(x1+h,yc+h,Zf),'1nw':(x1-h,yc+h,Zf),'1se':(x1+h,yc-h,Zf)}
def res(p):
    c=np.concatenate([p[:5],[c0[5]],[p[5]]]); P=pts(p[6:]); r=[]
    for n,U,V in obs: u=proj(c,P[n]); r+=[(u[0]-U)/4,(u[1]-V)/4]
    r+=[(p[6]-.94)/.05,(p[7]-79.85)/.08,(p[8]-83.76)/.08,(p[9]+69.72)/.08]; return r
p0=np.concatenate([c0[:5],[c0[6]],[.94,79.85,83.76,-69.72]]); s=least_squares(res,p0,x_scale=[1,1,1,10,10,10,.1,.1,.1,.1]); p=s.x; print('cam',np.round(p[:6],2),'h,x1,x2,yc',np.round(p[6:],3)); print('res px',np.round(np.array(s.fun[:12])*4,1))
c=np.concatenate([p[:5],[c0[5]],[p[5]]]); np.save('/tmp/claude-0/s/948675706019/scratchpad/plaza/cam1224.npy',c)
def onplane(ax,val,U,V): d=ray(c,U,V); i='xyz'.index(ax); return c[:3]+d*(val-c[i])/d[i]
h,x1,x2,yc=p[6:]
for n,U,V in (('ped top',2382,1251),('band top',2382,1330),('band bottom',2382,1348),('line2',2382,1396),('course',2382,1552),('floor',2382,1632)): print(n,np.round(onplane('y',yc+h,U,V),3))
print('step edges (y at front): '); 
for n,U,V,zz in (('floor edge',2000,1677,46.75),('floor edge',2800,1590,46.75),('floor nose NW',3430,1507,46.75)): print(n,np.round(onplane('z',zz,U,V),3))
for n,U,V in (('W jamb blocks outer',2835,1100),('W jamb inner',2757,1100),('W opening lintel bot',2640,360),('door L',1830,1100),('door R',1370,1100),('door head',1600,860),('door foot',1620,1500),('doorstep top front',1620,1535)): print(n,np.round(onplane('y',-72.21,U,V),3),np.round(onplane('y',-72.7,U,V),3))
