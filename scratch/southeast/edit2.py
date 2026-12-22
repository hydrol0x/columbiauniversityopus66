f='tools/campus_layout.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('hring(50.4, -208, 74.8, -192.8)\n','')
rep('add("litter", "south", Polygon([(71.2','add("mulch", "south", Polygon([(71.2'); rep('add("litter", "south", Polygon([(71.4','add("mulch", "south", Polygon([(71.4')
import re
for t in ('R(49.4, -143.4, 75.7, -145.0)','R(49.4, -189.4, 50.7, -143.4)','R(49.4, -207.9, 50.7, -192.9)','R(50.6, -189.4, 75.4, -188.2)','R(50.6, -193.8, 75.4, -192.8)','R(74.6, -185.2, 75.4, -149.0)','R(74.6, -207.9, 75.4, -196.6)'): rep('add("ivy", "south", '+t,'add("mulch", "south", '+t)
rep('add("bluestone", "vam", NPAVE); add("bluestone", "vam", SPAVE)','add("plaza", "vam", NPAVE); add("plaza", "vam", SPAVE)')
rep('else (44.0, y)))','else (42.5, y)))')

rep('for y in (-152, -160, -168, -176): pt("bench", 49.7, y, -90)\n','')
rep('(88, -165), (88, -172), (90, -212), (90, -220), ','')
rep('(-49.2, -146), (48.6, -146), (-49.2, -192), (47.8, -192), ','(-49.2, -146), (-49.2, -192), ')
rep('pt("tempietto", 84.9, -191.4)','pt("tempietto", 85.95, -191.02)')
# trees
for t in ('(72, -152, 22, "American Elm"), (83, -160, 24, "American Elm"), (88, -170, 26, "American Elm"), (81, -176, 22, "American Elm"), (58, -196, 16, "Yoshino Cherry"), (77, -204, 18, "American Elm"), (90, -205, 22, "American Elm"), (88, -222, 24, "American Elm"),',
          "(91.5, -158.5, 24, 'American Elm'), (93, -166, 22, 'American Elm'), (80, -168, 18, 'American Elm'), (80, -196, 20, 'American Elm'), (95, -198, 22, 'American Elm'), (53, -206, 9, 'Yoshino Cherry'), ","(90, -215, 20, 'American Elm'), "): rep(t,'')
rep('(43.4, -212, 10, "Yoshino Cherry"), ','')
rep('''CONIFERS = [''','''# the south-east quadrangle: trunks triangulated in seconds 1396 to 1576 and checked against the lidar
TREES += [(80.4, -156.6, 20, "American Elm"), (80.2, -165.4, 18, "American Elm"), (79.95, -178.2, 20, "American Elm"), (91.6, -158.6, 26, "American Elm"), (91.7, -169.8, 20, "American Elm"), (91.6, -178.7, 18, "American Elm"),
          (80.1, -204.3, 18, "American Elm"), (79.9, -214.2, 18, "American Elm"), (91.1, -204.3, 20, "American Elm"), (90.9, -213.8, 20, "American Elm"), (91.4, -221.2, 20, "American Elm"),
          (72.6, -170, 16, "Yoshino Cherry"), (53.6, -196.3, 14, "Yoshino Cherry"), (52.6, -222.6, 9, "Dogwood"), (52.2, -229.9, 9, "Dogwood"), (42.2, -218.6, 10, "Yoshino Cherry"), (42.0, -232.6, 10, "Yoshino Cherry"), (57.0, -210.0, 9, "Yoshino Cherry"), (72.2, -210.2, 12, "Yoshino Cherry")]
CONIFERS = [''')
open(f,'w').write(s)
