import pickle, shapely; from shapely.geometry import box; from shapely.ops import unary_union as U
L=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/lay.pkl','rb')); road=L['road']
polys=lambda g:[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon']
b=box(-345,211,-325,216); print([[(round(x,1),round(y,1)) for x,y in p.exterior.coords] for p in polys(road.intersection(b))])
c=road.buffer(.9,join_style=2).buffer(-.9,join_style=2).difference(road.buffer(.02))
for p in polys(c):
    if p.area>.3: print('gap',round(p.area,2),[round(v,1) for v in p.bounds])
b=box(-404,138,-394,152)
for n,g in L['LAY']+[['wall',L['wallg']],['stair',L['stairg']]]:
    for p in polys(g.intersection(b)):
        if p.area>.05: print(n, round(p.area,2), [round(v,2) for v in p.bounds])
