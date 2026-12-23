import re
p='tools/campus_layout.py'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('def z_upper(x, y):\n    base = 46.55','''# Round Earl Hall the ground falls by a metre towards Broadway: medians of the ground points of the 2017 lidar (the plane used before stood up to 56 cm too high north-west of the hall)
EBOWLX = [-101, -97, -93, -89, -85, -81, -77, -73, -69, -65, -61, -57, -53, -49, -45]
EBOWL = [(-15, [45.44, 45.44, 45.43, 45.53, 45.63, 45.70, 45.80, 45.91, 45.98, 46.02, 46.08, 46.10, 46.12, 46.17, 46.21]), (-11, [45.36, 45.40, 45.46, 45.60, 45.68, 45.78, 45.88, 45.97, 46.04, 46.10, 46.12, 46.09, 46.22, 46.26, 46.28]),
         (-7, [45.34, 45.42, 45.46, 45.54, 45.62, 45.72, 45.85, 45.96, 46.05, 46.10, 46.12, 46.09, 46.24, 46.32, 46.36]), (0, [45.37, 45.40, 45.45, 45.52, 45.60, 45.70, 45.80, 45.92, 46.04, 46.12, 46.16, 46.17, 46.25, 46.32, 46.38]),
         (7, [45.36, 45.42, 45.46, 45.50, 45.54, 45.64, 45.76, 45.90, 46.04, 46.14, 46.17, 46.18, 46.32, 46.37, 46.37]), (12, [45.42, 45.46, 45.46, 45.46, 45.50, 45.62, 45.73, 45.87, 46.00, 46.12, 46.17, 46.20, 46.30, 46.35, 46.33]),
         (16, [45.40, 45.46, 45.50, 45.45, 45.47, 45.60, 45.71, 45.81, 45.96, 46.05, 46.14, 46.22, 46.28, 46.28, 46.26]), (22, [45.44, 45.44, 45.46, 45.43, 45.46, 45.55, 45.64, 45.69, 45.80, 45.93, 46.02, 46.14, 46.24, 46.27, 46.29]),
         (30, [45.42, 45.40, 45.43, 45.42, 45.45, 45.52, 45.62, 45.67, 45.74, 45.85, 45.96, 46.07, 46.18, 46.22, 46.24]), (40, [45.42, 45.42, 45.42, 45.42, 45.46, 45.58, 45.69, 45.80, 45.90, 45.97, 46.05, 46.13, 46.18, 46.18, 46.16]),
         (46, [45.42, 45.40, 45.42, 45.42, 45.48, 45.63, 45.73, 45.85, 45.98, 46.06, 46.10, 46.12, 46.14, 46.14, 46.11]), (54, [45.40, 45.40, 45.38, 45.42, 45.46, 45.60, 45.78, 45.91, 46.00, 46.07, 46.10, 46.10, 46.12, 46.15, 46.15])]
def z_upper(x, y):
    z = z_upper0(x, y)
    if x < -41 and -24 < y < 63.5: k = min(1, (-41 - x) / 4) * min(1, (y + 24) / 9) * min(1, (63.5 - y) / 6.5); z += k * (lerp(y, [q[0] for q in EBOWL], [lerp(x, EBOWLX, q[1]) for q in EBOWL]) - z)
    return z
def z_upper0(x, y):
    base = 46.55''')
r('ZF = {k[2:]: v for k, v in list(globals().items()) if k.startswith("z_")}','ZF = {k[2:]: v for k, v in list(globals().items()) if k.startswith("z_") and k != "z_upper0"}')
r('def z_earlw(x, y):  return lerp(x, [-118.4, -114.4, -110, -104.4], [41.35, 41.85, 43.0, 45.05])   # lawn and path climbing from Broadway to Earl Hall','''def z_earlw(x, y):  return lerp(x, [-118.4, -117.4, -114.5, -113, -112, -110, -108, -106, -104.4], [41.95, 42.25, 42.78, 43.23, 43.45, 43.80, 44.15, 44.70, 45.08])   # lawn climbing from Broadway to Earl Hall (lidar: the old slope lay up to 1.2 m too low)
def z_earlp(x, y):  return lerp(x, [-118.4, -116, -115.3], [41.68, 41.73, 41.78])      # the path from the gate to its steps''')
r('[45.5, max(45.76, z_upper(x, y))])','[45.28, z_upper(x, y)])')
r('add("concrete", "earlw", R(-118.4, -.75, -114.4, 2.15))','add("concrete", "earlp", R(-118.4, -.75, -115.3, 2.15))')
r('stair((-114.4, -.75, -110.9, 2.15), "E", 41.85, 43.3); stair((-110.9, -.75, -109.8, 2.15), "E", 43.3, 43.3); stair((-109.8, -.75, -104.4, 2.15), "E", 43.3, 45.5)','stair((-115.3, -.75, -110.1, 2.15), "E", 41.78, 43.55); stair((-110.1, -.75, -108.9, 2.15), "E", 43.55, 43.55); stair((-108.9, -.75, -104.4, 2.15), "E", 43.55, 45.28)')
# ground north-west of the hall
r('add("ivy", "upper", Polygon([(-99, 17.4), (-94.6, 15.2), (-90.4, 17.2), (-88.8, 20), (-88.8, 39.4), (-99, 39.4)]));','add("lawn", "upper", curved([(-99, 14.9), (-90.0, 14.2), (-88.5, 16.4), (-88.5, 39.4), (-99, 39.4)], .3)); add("ivy", "upper", curved([(-97.4, 9.4), (-86.0, 9.4), (-86.0, 13.0), (-97.4, 12.6)], .3));')
r('hedge([[-97.0, 38.7], [-89.6, 38.7], [-89.6, 20.4], [-91.0, 17.9], [-94.6, 16.0]], 1.35, 1.12)','hedge([[-90.4, 14.75], [-92.9, 15.2], [-98.2, 15.45]], 1.05, 1.1)      # April 2026: grass and one bench beside the brick path to Mathematics, the old high hedge along it is gone (drone2 300 of 2022 too)\nfor y_ in (3.2, -1.8): hedge([[-115.2, y_], [-104.7, y_]], .95, .85)      # beside the steps up from Broadway and along the top of the bank before the west door (drone2 202, lidar)\nhedge([[-103.85, 3.2], [-103.85, 9.6]], 1.3, .95); hedge([[-103.85, 12.4], [-103.85, 16.8]], 1.3, .95); hedge([[-103.85, -1.8], [-103.85, -9.4]], 1.3, .95)')
# lamps: Lewisohn's walk a little further west, the two on the bank and the one at the forecourt
r('(-58.1, -42.9), (-70.9, -42.7), (-84.3, -42.55),','(-58.45, -42.9), (-71.25, -42.7), (-84.65, -42.55), (-110.4, 4.3), (-109.6, -2.75), (-104.6, 10.9), (-98.4, 16.3),')
r('(-57.2, -49.3, 37, "American Elm"), ','') if '(-57.2, -49.3, 37, "American Elm"), ' in s else print('ELM?',re.findall(r'.{30}\(-57\.2, -49\.3.{60}',s))
r('(-55.7, -36.4, 49,','(-56.5, -36.3, 49,')
open(p,'w').write(s)
p='src/b_lewisohn.cpp'; s=open(p).read()
r('x0 = k ? -109.95f : -114.25f, x1 = k ? -104.2f : -109.95f, z0 = k ? 43.3f + ex : 41.85f + ex - .03f, zm = k ? 45.5f + ex : 43.3f + ex, xm = k ? -104.55f : -110.8f;','x0 = k ? -108.95f : -115.2f, x1 = k ? -104.2f : -108.95f, z0 = k ? 43.55f + ex : 41.78f + ex - .03f, zm = k ? 45.28f + ex : 43.55f + ex, xm = k ? -104.55f : -110.1f;')
r('{-104.26f, q.y, 45.60f}','{-104.26f, q.y, 45.36f}')
open(p,'w').write(s)
p='src/area_benches.cpp'; s=open(p).read()
r('{"cu_bench", -60.3f, 9.3f, 90},','{"cu_bench", -60.3f, 9.3f, 90}, {"cu_bench", -88.95f, 21.0f, 90},\n    // before its west door and north-west corner (drone2 202)\n    {"cu_bench", -100.75f, 4.1f, -90}, {"cu_bench", -100.75f, -3.3f, -90}, {"cu_bench", -98.4f, 8.6f, 180},')
open(p,'w').write(s)
p='src/b_earl.cpp'; s=open(p).read()
r('const float Z0 = 45.3f,','const float Z0 = 44.9f,')
r('b.box({-hw - .50f, -.75f, Z0}, {hw + .50f, .02f, zg + .035f}, M_GRANITE, 8 | 16);','b.box({-hw - .50f, -.75f, Z0}, {hw + .50f, .02f, zg + .035f}, M_GRANITE, 8 | 16); for (int j = 1; j < 3; j++) b.box({-hw - .50f - .42f * j, -.75f - .36f * j, Z0}, {hw + .50f + .42f * j, .02f, zg + .035f - .145f * j}, M_GRANITE, 8 | 16);')
r('- .045f, 45.8f}','- .045f, zg2 - .1f}')
open(p,'w').write(s)
p='src/area_earlcourt.cpp'; s=open(p).read()
r('''    // the call box on the lamp post''','''    // brass-coloured hand rails on both sides of the two flights up from Broadway (drone2 202)
    m.tint = {190, 182, 160}; for (float y : {-.55f, 1.95f}) for (int k = 0; k < 2; k++) { const vec3 a = k ? vec3{-109.2f, y, 43.55f} : vec3{-115.6f, y, 41.78f}, e = k ? vec3{-104.1f, y, 45.28f} : vec3{-109.8f, y, 43.55f}; const vec3 a1 = a + vec3{.35f, 0, .92f}, e1 = e + vec3{-.3f, 0, .92f}; m.tube({a + vec3{.05f, 0, .90f}, a1, e1, e + vec3{0, 0, .92f}}, .021f, 8, M_ALU); for (float t : {.04f, .35f, .66f, .97f}) { vec3 p = mix(a1, e1, t); m.cyl(p - vec3{0, 0, 1.0f}, p, .019f, .019f, 8, M_ALU, false); } }
    // the call box on the lamp post''')
r('q.range(.47f, .56f), q.range(.78f, .94f), {uint8_t(196 + q.i(24)), 208, 176}','q.range(.52f, .60f), q.range(.74f, .88f), {uint8_t(150 + q.i(18)), 166, 150}'); r('x += .86f','x += .84f')
r('4.4f, {214, 220, 190}','4.4f, {168, 176, 160}'); r('2.1f, {206, 216, 200}); plant(w, "rhodo", -73.2f, -10.6f, 1.1f, 2.2f, {210, 220, 196})','2.1f, {170, 178, 160}); plant(w, "rhodo", -73.2f, -10.6f, 1.1f, 2.2f, {174, 180, 158})')
open(p,'w').write(s)
