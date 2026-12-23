import sys,re
for l in open(sys.argv[1]):
    if not l.startswith('indoors'): continue
    a=float(l.split()[1]); m=re.search(r'at \((-?[\d.]+), (-?[\d.]+), ([\d.]+)\)',l); x,y=float(m[1]),float(m[2])
    if abs(x)<330 and abs(y)<330: print('%6.0f %7.1f %7.1f z%s %s'%(a,x,y,m[3],l[l.find("ceiling")+8:].split(', in from')[0]))
