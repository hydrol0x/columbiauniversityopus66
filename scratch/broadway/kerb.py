import sys,json,numpy as np,shapely
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
from terr0 import *
G=ground(sys.argv[1]) if len(sys.argv)>1 else ground('/home/user/columbiauniversityopus66/assets/world/ground.bin') 
def outl(nm,x0,x1,y0,y1):
    T=np.concatenate([G[n] for n in nm]); m=(T[:,:,0].max(1)>x0)&(T[:,:,0].min(1)<x1)&(T[:,:,1].max(1)>y0)&(T[:,:,1].min(1)<y1); p=shapely.polygons(T[m][:,:,:2].astype(float)); return shapely.union_all(shapely.buffer(p,.003)).buffer(-.003)
if __name__=='__main__':
    R=outl(['road','paint','median'],-175,-110,-300,250)
    for y in list(range(-300,250,12)):
        l=shapely.LineString([(-175,y),(-112,y)]).intersection(R); print(y,[ (round(g.bounds[0],2),round(g.bounds[2],2)) for g in (l.geoms if hasattr(l,'geoms') else [l]) if g.length>.05])
    print({k:len(v) for k,v in G.items()})
