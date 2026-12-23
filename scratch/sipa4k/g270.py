import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/sipa4k/'; sys.path.insert(0,S)
from ba import ray,proj
c=json.load(open(S+'ba.json'))['c']['drone1:270']
def g(u,v,z=48.4): d=ray(c,u,v); t=(z-c[2])/d[2]; return np.round(np.array(c[:3])+d*t,2).tolist()
def A(x,y,z=48.4): return g(1850+x/1.5,1500+y/1.5,z)      # x2 crop
def h(foot,top,cr=A):      # height of a point above a foot point, both in the crop
    p=np.array(cr(*foot)); q=1850+top[0]/1.5,1500+top[1]/1.5; import scipy.optimize as o; return round(float(o.brentq(lambda z: proj(c,(p[0],p[1],z))[1]-q[1],48.3,53)-48.4),2)
