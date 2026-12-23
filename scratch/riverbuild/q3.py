import sys; src=open('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/lay.py').read(); i=src.index('# ------------------------------------------------------------------ layers'); sys.argv=['x','assets/world']; sys.path.insert(0,'tools'); exec(src[:i])
for n in OLD:
    if not len(OLD[n]): continue
    a=np.asarray(OLD[n],float)[:,:,:2]; g=shapely.polygons(a)
    for q in [(-328,214),(-333,217),(-325,210),(-320,214)]:
        if shapely.contains_xy(g,*q).any(): print(n,q)
o=oldpoly(["road","paint","median"]); print(o.geom_type, shapely.contains_xy(o,-333,217), shapely.contains_xy(o,-325,210))
o2=o.intersection(box(-470,-760,X1+12,760)); print(shapely.contains_xy(o2,-333,217),o2.geom_type)
for x,y in [(-328,214),(-326,216),(-330,214),(-334,215.5),(-333,216),(-331,212),(-328,218)]:
    print((x,y),[n for n in OLD if len(OLD[n]) and shapely.contains_xy(shapely.polygons(np.asarray(OLD[n],float)[:,:,:2]),x,y).any()])
print('---')
for x,y in [(-328.13,214.21),(-326.17,216.31),(-333.13,216.37),(-331.3,212.4),(-325.3,210.3),(-320.3,208.3),(-330.3,219.1)]:
    print((x,y),[n for n in OLD if len(OLD[n]) and shapely.contains_xy(shapely.polygons(np.asarray(OLD[n],float)[:,:,:2]),x,y).any()], shapely.contains_xy(o,x,y))
b=box(-338,204,-315,226); import shapely as sh
q=o2.intersection(b); print([(round(p.area,1),[round(v,1) for v in p.bounds]) for p in polys(q)])
i2=src.index('# trodden line'); 
