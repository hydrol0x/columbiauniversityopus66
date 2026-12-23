import sys,os,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; sys.argv0=sys.argv; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
v.FOV,v.K1,v.K2=55.5,-.08,.01; v.W,v.H=3840,2160
P=json.load(open(S+'/refvid/tour.poses.json'))
try: P.update(json.load(open(S+'/sgrounds/mypose.json')))
except Exception: pass
def cam(s): return P[str(s)] if str(s) in P else P['%d'%s]
def ray(s,U,V,und=True):
    """pixels of the undistorted 3840x2160 picture (what film.py shows)"""
    c=cam(s); f=v.focal(c[5]); r=np.array([(U-1920)/f,(V-1080)/f,1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),r/np.linalg.norm(r)
def ground(s,U,V,z): p,d=ray(s,U,V); return np.round(p+d*(z-p[2])/d[2],2)
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2),np.round(t,1)
def proj(s,X):
    c=cam(s); f=v.focal(c[5]); q=v.basis(c[3],c[4],c[6])@(np.array(X,float)-c[:3]); return np.round([1920+f*q[0]/q[2],1080+f*q[1]/q[2]]),round(float(q[2]),1)
