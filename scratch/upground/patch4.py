f='tools/campus_layout.py'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('from shapely.ops import unary_union\n','from shapely.ops import unary_union\nfrom shapely import affinity\n')
r('add("brick", "kterr", unary_union([R(50, -73, 117.9, -61.2), R(77.7, -61.3, 117.9, -59.3)]));','KSTEPS = R(78.1, -61.5, 95.0, -58.9)      # four broad steps from the terrace down to the lawns (lidar profile at x 80 to 94; their piers at 868 and 1212)\nadd("brick", "kterr", unary_union([R(50, -73, 117.9, -61.2), R(77.7, -61.3, 117.9, -59.3)]).difference(KSTEPS));')
r('add("palestone", "kterr", R(77.7, -60.6, 100.3, -59.3));','add("palestone", "kterr", R(94.9, -60.6, 100.3, -59.3)); add("palestone", "kterr", R(77.7, -62.0, 95.4, -61.5));')
r('stair((72.7, 18.1, 100, 19.4), "N", 45.45, 46.0, "brick")','stair((78.1, -61.5, 95.0, -59.35), "S", 45.55, "kterr", "pinkgranite"); STAIRS[-1]["tint"] = [214, 200, 196]\nstair((72.7, 18.1, 100, 19.4), "N", 45.45, 46.0, "brick")')
r('; pt("letrobe", -49.8, 0)',''); r('pt("reclining", -72.6, 59.8, 0); ','')
r('    if top and top[0][0] not in ("lawn", "ivy", "mulch", "gravel"): add(','    if top and top[0][0] in ("leafbed", "litter") and top[0][1] == "upper": add("mulch", top[0][1], Polygon([(x + q * math.cos(a / 14 * math.pi), y + q * math.sin(a / 14 * math.pi)) for a in range(28) for q in [1.75 + .22 * math.sin(a * .9 + x) + .13 * math.sin(a * 2.1 + y)]]))      # bare earth round the planes, free of leaves (286, 346, 364)\n    elif top and top[0][0] not in ("lawn", "ivy", "mulch", "gravel", "leafbed", "litter"): add(')
open(f,'w').write(s)
