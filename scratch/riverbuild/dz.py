import struct,numpy as np,json
from scipy.ndimage import map_coordinates
d=open('assets/world/riverside_z.bin','rb').read(); x0,y0,st=struct.unpack_from('<fff',d,0); w,h=struct.unpack_from('<ii',d,12); Z=np.frombuffer(d,np.float32,w*h,20).reshape(h,w)
t=open('assets/world/terrain.bin','rb').read(); a0,b0,s2=struct.unpack_from('<fff',t,0); w2,h2=struct.unpack_from('<ii',t,12); T=np.frombuffer(t,np.float32,w2*h2,20).reshape(h2,w2)
f=lambda x,y: map_coordinates(Z,[np.atleast_1d(np.asarray(y,float)-y0)/st,np.atleast_1d(np.asarray(x,float)-x0)/st],order=1,mode="nearest")[0]
g=lambda x,y: map_coordinates(T,[np.atleast_1d(np.asarray(y,float)-b0)/s2,np.atleast_1d(np.asarray(x,float)-a0)/s2],order=1,mode="nearest")[0]
print(x0,y0,st,w,h,'x to',x0+st*(w-1),'y to',y0+st*(h-1))
R=json.load(open('assets/world/riverside.json'))
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
road=unary_union([Polygon(p['rings'][0],p['rings'][1:]).buffer(0) for p in R['missing'] if p['mat']=='road'])
for y in range(-690,700,30):
    I=road.intersection(LineString([(-460,y),(-290,y)]))
    xs=[]
    for q in (I.geoms if hasattr(I,'geoms') else [I]):
        if q.is_empty: continue
        a=np.array(q.coords)[:,0]; xs.append((a.min(),a.max()))
    s=''
    for a,b in xs: s+=' [%.0f..%.0f: new %.2f %.2f %.2f old %.2f %.2f %.2f]'%(a,b,f(a,y),f((a+b)/2,y),f(b,y),g(a,y),g((a+b)/2,y),g(b,y))
    print(y,s)
