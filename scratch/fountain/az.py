import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/fountain'); from joint import *
def az(k,uv,r):
    "azimuth in degrees where the ray first meets the cylinder of radius r (near side)"
    o,d=ray(k,uv); e=o[:2]-c; a=(d[:,:2]**2).sum(1); b=d[:,:2]@e; q=b*b-a*(e@e-r*r); s=(-b-np.sqrt(np.maximum(q,0)))/a; p=o+d*s[:,None]; return np.degrees(np.arctan2(p[:,1]-c[1],p[:,0]-c[0])),p[:,2]-t.Z0
