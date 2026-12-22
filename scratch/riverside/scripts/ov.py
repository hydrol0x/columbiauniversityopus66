import sys,os,json,numpy as np,cv2,shapely
os.chdir('/tmp/claude-0/s/948675706019/scratchpad');sys.path.insert(0,'.');_a=sys.argv;sys.argv=['x']
from crop import *
sys.argv=_a
from shapely.geometry import shape,box
def loc(g): return shapely.transform(g,lambda c: np.stack(ll2loc(c[:,0],c[:,1]),1))
def layer(n):
    out=[]
    for f in json.load(open(f'riverside/raw/{n}.geojson'))['features']:
        if f['geometry']: out.append((loc(shapely.force_2d(shape(f['geometry']))),f['properties']))
    return out
def rings(g):
    if g.geom_type=='Polygon': return [np.array(g.exterior.coords)]+[np.array(r.coords) for r in g.interiors]
    if g.geom_type in('LineString','LinearRing'): return [np.array(g.coords)]
    if hasattr(g,'geoms'): return [r for q in g.geoms for r in rings(q)]
    return []
class V:
    def __init__(s,x0,y0,x1,y1,ppm,st=10,bg=None):
        s.b=(x0,y0,x1,y1);s.p=ppm;s.I=(crop(x0,y0,x1,y1,ppm) if bg is None else bg).copy();s.st=st
    def P(s,a): a=np.asarray(a,float).reshape(-1,2);return np.stack([(a[:,0]-s.b[0])*s.p,(s.b[3]-a[:,1])*s.p],1).round().astype(np.int32)
    def line(s,g,c,w=1):
        for r in (rings(g) if hasattr(g,'geom_type') else [np.asarray(g)]): cv2.polylines(s.I,[s.P(r)],False,c,w,cv2.LINE_AA)
    def fill(s,g,c,a=.35):
        J=s.I.copy();cv2.fillPoly(J,[s.P(r) for r in rings(g)],c);s.I=cv2.addWeighted(J,a,s.I,1-a,0)
    def pt(s,x,y,c,r=4,w=-1): cv2.circle(s.I,tuple(int(v) for v in s.P([(x,y)])[0]),r,c,w,cv2.LINE_AA)
    def txt(s,x,y,t,c=(0,255,255)): p=s.P([(x,y)])[0];cv2.putText(s.I,t,(int(p[0]),int(p[1])),0,.4,(0,0,0),3);cv2.putText(s.I,t,(int(p[0]),int(p[1])),0,.4,c,1)
    def save(s,f):
        cv2.imwrite(f,grid(s.I,*s.b,s.p,s.st),[1,88])
