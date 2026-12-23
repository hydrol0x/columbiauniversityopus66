import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,numpy as np
from scipy.optimize import least_squares
v=film.v
def cam(t): f,s=film.view(t); film.size(3840,2160); return film.poses(f)[s]
def tri(name,obs,x0=(119,-100,48)):
    C=[(cam(t),u,w) for t,u,w in obs]
    def r(p):
        o=[]
        for c,u,w in C:
            q=v.project(np.array([p]),c)[0][0]; o+= [q[0]-u]+([q[1]-w] if w else [])
        return o
    s=least_squares(r,x0,loss='soft_l1',f_scale=8); print(name,s.x.round(2),'res',np.round(r(s.x)).tolist())
if __name__=='__main__':
    tri('pylon N cap',[('tour:1196',2519,1272),('tour:1060',1910,1605)])
    tri('lamp a',[('tour:1196',2430,1378),('tour:1060',2005,1658)])
    tri('lamp a2',[('tour:1196',2430,1378),('tour:1060',2040,1692)])
    tri('lamp 1040a',[('tour:1040',3638,988),('tour:1196',2430,1378)])
    tri('lamp 1040b',[('tour:1040',3819,1034),('tour:1196',2430,1378)])
    tri('lamp 1182a',[('tour:1182',840,1388),('tour:1040',3638,988)])
    tri('lamp 1182b',[('tour:1182',968,1400),('tour:1040',3819,1034)])
    tri('lamp 1182b 1060',[('tour:1182',968,1400),('tour:1060',2005,1658)])
    tri('lamp 1182a 1060',[('tour:1182',840,1388),('tour:1060',1760,1695)])
    for t in ('tour:1040','tour:1060','tour:1196','tour:1182'): print(t,[v.project(np.array([p]),cam(t))[0][0].round().tolist() for p in ((117,-102.2,47.9),(117,-108.2,47.9),(117,-96.1,50),(117,-113.8,50))])
