import re
f='tools/campus_layout.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# levels east of x 58
i=s.index("def z_upper(x, y):"); j=s.index("def z_earlw(x, y):")
s=s[:i]+'''# East of Buell the lawns and walks between the chapel, Philosophy and Kent lie in a shallow bowl: medians of the ground points of the 2017 lidar on lines of equal y
BOWL = [(-12.6, [46.27, 46.14, 46.12, 46.01, 45.76, 45.61, 45.45, 45.40, 45.40, 45.42, 45.50]), (-22, [46.32, 46.22, 46.10, 46.05, 45.96, 45.65, 45.50, 45.43, 45.43, 45.50, 45.56]), (-36, [46.30, 46.22, 46.17, 46.12, 46.08, 45.88, 45.66, 45.57, 45.51, 45.50, 45.45]),
        (-48, [46.22, 46.12, 46.04, 45.86, 45.75, 45.66, 45.62, 45.59, 45.57, 45.55, 45.55]), (-59, [46.20, 46.10, 46.06, 45.98, 45.88, 45.80, 45.64, 45.52, 45.51, 45.50, 45.45])]
BOWLX = [56, 60, 64, 68, 72, 76, 80, 84, 88, 95, 101]
def z_upper(x, y):
    base = 46.55 - 0.012 * max(0, abs(x) - 42) - 0.004 * abs(y - 0)
    if x > 54 and -60.6 < y < -5: k = min(1, (x - 54) / 4) * min(1, (-5 - y) / 6); base += k * (lerp(-y, [-q[0] for q in BOWL], [lerp(x, BOWLX, q[1]) for q in BOWL]) - base)
    t = min(1, max(0, (y - 56) / 8))          # north of the walk behind Low the paving follows the 2017 lidar
    return max(45.4, base + (lerp(abs(x), [22, 40], [46.47, 46.25]) - base) * t)
def z_kterr(x, y):  return lerp(x, [54, 58, 90, 97, 108], [46.27, 46.2, 46.2, 46.27, 46.36])      # the terrace before Kent, level, then climbing a little to the east (seconds 1204 to 1212; lidar)
def z_kslope(x, y): return lerp(y, [-61.6, -59.0], [z_kterr(x, y), z_upper(x, -58.9)])                  # down from it to the lawn, west of the balustrade
def z_lowpath(x, y):return 46.72             # the raised walk along Low's basement, one low step above the beds (2017 lidar 46.67 to 46.75)
def z_neramp(x, y): return lerp((x + y - 41.8) / 2 ** .5, [0, 5.75], [46.74, z_upper(25, 25)])          # flagged slope to the basement door on the north-east diagonal
'''+s[j:]
# beds round Low
i=s.index("# ---- upper campus: beds and lawns around Low"); j=s.index("bed(-38, 43.3, -27.5, 60, m=\"ivy\")")
s=s[:i]+'''# ---- upper campus: beds and lawns around Low --------------------------------
# Outlines from the hedges and walks in the 2017 lidar (.1 m), the leaf-off aerial and the tour's frames 278 to 404; the west side is the mirror image to .3 m.
def bed(*r, m="ivy", both=False): add(m, "upper", R(*r), both)
def curved(c, r): return Polygon(c).buffer(-r, join_style=2).buffer(r, 6)           # the same outline with rounded corners
def west(c): return [(round(-.3 - x, 2), y) for x, y in c][::-1]
BEDS_E = [[(15.8, -43.4), (23.75, -43.4), (23.75, -29.2), (23.0, -26.0), (20.4, -22.5), (18.9, -21.6), (15.8, -21.6)],                       # beside the great steps
          [(26.35, -43.8), (38.5, -43.8), (38.5, -27.1), (28.3, -27.1), (26.35, -29.0)],                                                      # the two with the old planes, south
          [(22.9, -18.9), (27.4, -24.0), (38.4, -24.0), (38.4, -4.7), (31.3, -4.7), (31.3, -18.9)], [(31.3, 4.7), (38.4, 4.7), (38.4, 23.8), (27.0, 23.8), (25.55, 24.65), (20.5, 19.6), (21.2, 18.9), (31.3, 18.9)],      # lawns either side of the exedra
          [(26.2, 28.8), (28.5, 26.4), (38.5, 26.4), (38.5, 38.2), (26.2, 38.2)],                                                              # and north
          [(-.15, 37.8), (-.15, 32.3), (19.0, 32.3), (19.0, 21.2), (19.6, 20.5), (24.65, 25.55), (23.9, 27.2), (23.9, 37.8)]]                 # along Low's north side, from the middle to the ramp
BEDS_W = [west(c) for c in BEDS_E]; BEDS_W[3] = west([(31.3, 4.7), (38.4, 4.7), (38.4, 24.1), (28.2, 24.1), (23.0, 18.9), (31.3, 18.9)]); BEDS_W[5] = west([(-.15, 37.8), (-.15, 32.3), (19.0, 32.3), (19.0, 22.5), (23.9, 27.2), (23.9, 37.8)])      # no ramp on this side: brick runs up to the steps of the door
for k, (c, d) in enumerate(zip(BEDS_E, BEDS_W)):
    for q in (c, d): add("lawn" if k in (2, 3) else "ivy", "upper", curved(q, .35))
LOWPATH = unary_union([R(-31.7, -18.9, 31.4, 18.9), R(-19.2, -31.6, 19.0, 32.4), Polygon([(19.0, 22.2), (22.2, 19.0), (19, 18.5), (18.5, 19)]), Polygon([(-19.2, 22.2), (-22.4, 19.0), (-19, 18.5), (-18.5, 19)])]).difference(R(-20, -50, 20, -29.7))
add("concrete", "lowpath", LOWPATH)
add("concrete", "neramp", Polygon([(20.3, 21.5), (21.5, 20.3), (25.55, 24.35), (24.35, 25.55)]))
bed(-55.9, -14.0, -43.9, 14.6)
for xc, s_ in ((38.3, 1), (-38.6, -1)): add("ivy", "upper", Point(xc, 0).buffer(6.6, 32).intersection(R(min(xc, xc - s_ * 7.0), -5.9, max(xc, xc - s_ * 7.0), 5.9))); add("limestone", "upper", Point(xc, 0).buffer(4.35, 32).intersection(R(min(xc, xc - s_ * 4.8), -4.4, max(xc, xc - s_ * 4.8), 4.4)))      # low shrubs behind the curved seats
'''+s[j:]
rep('bed(-38, 43.3, -27.5, 60, m="ivy")','bed(-38.7, 43.3, -26.6, 60, m="lawn")')
# west quad
rep('add("lawn", "upper", R(-84.7, 17.4, -44.4, 39.6)); add("lawn", "upper", R(-85, 41.2, -44.4, 58.2)); add("lawn", "upper", R(-85, 58, -53.6, 63))',
    'add("lawn", "upper", curved([(-86.9, 15.9), (-43.9, 15.9), (-43.9, 38.6), (-45.6, 40.3), (-86.9, 40.3)], .5)); add("lawn", "upper", curved([(-86.7, 42.0), (-45.6, 42.0), (-43.9, 43.4), (-43.9, 57.6), (-55.0, 57.6), (-55.0, 63), (-82.6, 63), (-86.7, 58.6)], .5))')
rep('add("concrete", "upper", R(-85, 39.6, -44.4, 41.2))','add("concrete", "upper", R(-88, 40.3, -43.9, 42.0))')
rep('bed(-99, 45, -87.4, 63.2); bed(-99, 18.5, -87.6, 37);','add("ivy", "upper", Polygon([(-99, 41.9), (-88.0, 41.9), (-87.7, 56.0), (-90.4, 61.5), (-91.2, 63.2), (-99, 63.2)])); add("ivy", "upper", Polygon([(-99, 17.4), (-94.6, 15.2), (-90.4, 17.2), (-88.8, 20), (-88.8, 39.4), (-99, 39.4)]));')
rep('bed(-50.5, -42.2, -44.8, -16.8)','bed(-50.5, -43.4, -43.9, -15.4)')
rep('add("gravel", "upper", R(-84.5, -42, -45, -16.5))','add("gravel", "upper", R(-85.6, -43.4, -44.4, -15.4))')
rep('add("concrete", "upper", R(-88, -15.6, -44, -14.2))','add("concrete", "upper", R(-88, -15.4, -43.4, -14.0))')
rep('bed(-75, -13.4, -57, -6); bed(-75, 6.5, -57, 13.6)','bed(-76, -14.0, -57.4, -6); bed(-84, 6.5, -57.4, 14.6)')
# chapel and Avery
s=s.replace('[(43.4, 3.6), (56.3, 3.6), (56.3, 8), (59.2, 8), (59.2, 13.6), (43.4, 13.6)], [(43.4, -13.6), (59.2, -13.6), (59.2, -7.8), (56.3, -7.8), (56.3, -3.6), (43.4, -3.6)]','[(43.2, 3.6), (56.3, 3.6), (56.3, 8), (59.2, 8), (59.2, 13.8), (43.2, 13.8)], [(43.2, -14.0), (59.2, -14.0), (59.2, -7.8), (56.3, -7.8), (56.3, -3.6), (43.2, -3.6)]')
i=s.index("AVERY_BEDS = ["); j=s.index("\n",i)
s=s[:i]+'AVERY_BEDS = [[(43.2, 16.6), (44.4, 15.1), (54.9, 15.1), (54.9, 33.6), (43.2, 33.6)], [(43.3, 42.9), (54.4, 42.9), (54.4, 63.6), (49.6, 63.6), (43.3, 58.4)], [(43.4, 35.1), (50.4, 35.1), (50.4, 37.5), (43.4, 37.5)]]'+s[j:]
rep('add("lawn", "upper", R(55.6, -58.9, 94.6, -45.3)); add("lawn", "upper", R(43.3, -42.7, 69.4, -17.2));','add("lawn", "upper", unary_union([R(52.9, -61.2, 72.4, -45.0), R(72.3, -59.4, 85.4, -45.0)])); add("lawn", "upper", R(86.7, -59.3, 97.0, -45.0)); add("lawn", "upper", R(43.2, -43.4, 69.4, -15.6));')
rep('add("concrete", "upper", R(84.8, -54.5, 86.6, -44))','add("concrete", "upper", R(85.4, -59.3, 86.7, -44)); add("brick", "kterr", unary_union([R(50, -73, 117.9, -61.2), R(77.7, -61.3, 117.9, -59.3)])); add("brick", "kslope", R(72.4, -61.4, 77.7, -58.9))')
# the terrace's bands take its level
i=s.index('add("palestone", "upper", R(55.4, -60.6, 100.3, -58.9))'); j=s.index('add("concrete", "upper", R(55, -45, 86.4, -43.6))')
b=s[i:j]; b=b.replace('"upper"','"kterr"').replace('R(55.4, -60.6, 100.3, -58.9)','R(77.7, -60.6, 100.3, -59.3)').replace('-71.5, x + .32, -60)','-71.5, x + .32, -61.2)'); s=s[:i]+b+s[j:]
open(f,'w').write(s)
