f='tools/campus_layout.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('def z_jjlawn(x, y): return 39.63\n','def z_jjlawn(x, y): return 39.63\ndef z_gate114(x, y):return 38.0           # pavement level at the foot of the 114th Street gate\n')
rep('# before John Jay Hall\n','add("brick", "gate114", R(41.4, -262, 55.0, -259.55)); add("brick", "south", R(43.5, -260.75, 44.9, -259.3)); add("brick", "south", R(48.7, -260.75, 50.1, -259.3))     # the two gate piers stand on the upper level\n# before John Jay Hall\n')
open(f,'w').write(s)
f='src/props.cpp'; s=open(f).read(); a=s.index('static void tempietto('); b=s.index('static void chainRun('); s=s[:a]+s[b:]; rep(' else if (s == "tempietto") tempietto(w, x, y);',' /* tempietto: area_southeast.cpp */'); open(f,'w').write(s)
f='src/b_tourday.cpp'; s=open(f).read(); rep('vec2{48, -166}','vec2{59.3f, -170}'); open(f,'w').write(s)
