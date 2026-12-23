import re
def rd(f): return open(f).read()
R=re.compile(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',re.S)
f='src/b_dodge.cpp'; s=rd(f); n=[0]
def d(m):
    n[0]+=1; a,b=m.group(1),m.group(2)
    if n[0]==1: assert 'CU{250, 226, 204}' in a; return a.replace('CU{250, 226, 204}','CU{255, 234, 234}')
    return b.split('\n')[0]+'\n'+a.split('\n')[1]+'\n'
s=R.sub(d,s); assert n[0]==2; open(f,'w').write(s)
f='src/props.cpp'; s=rd(f)
def p(m):
    b=m.group(2); a='else if (s == "flagpole") w.put(s, {x, y, w.groundZ(x, y)}, 0, 0, 0, {}, 1.065f); /* 25.5 m in the lidar */'; assert a in b
    return b.replace(a,'else if (s == "flagpole") {} /* area_lowplaza.cpp */')
s=R.sub(p,s); open(f,'w').write(s)
f='tools/campus_layout.py'; s=rd(f)
def l(m):
    b=m.group(2); x='(-33.6, -60.4, 0), (32.6, -60.4, 0), '; assert x in b; b=b.replace(x,'')
    y='(20, -92), (25.1, -45.9)'; assert y in b; b=b.replace(y,'(20, -92), (-42.6, -44.3), (25.1, -45.9)')
    i=b.index('for x in (-24.0, 23.0):'); j=b.index('for x in (17.7, 22.35'); return b[:i]+b[j:]
s=R.sub(l,s); open(f,'w').write(s)
