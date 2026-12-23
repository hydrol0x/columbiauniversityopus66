import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from res import res
def R(a,*p):
    for x,y in p: assert a.count(x)==1,(a.count(x),x); a=a.replace(x,y)
    return a
res('src/props.cpp',lambda n,a,b: R(a,('vec2{50, -138}','vec2{57.5f, -138.6f}')))
def lay(n,a,b):
    A=a.splitlines(1); B=b.splitlines(1)
    if n==1: return R(a,('    return a + (c - a) * lerp(abs(x - XC), [10, 40], [1, 0])\n','    z = a + (c - a) * lerp(abs(x - XC), [10, 40], [1, 0])\n'+B[2]))
    if n==2: return R(a,('R(9.6, -204.2, 43.2, -127.9))','R(9.6, -204.2, 41.0, -127.9)); add("lawn", "south", R(41.0, -203.4, 44.3, -142.6))'))
    if n==3: return a+B[2]
    if n==4: return A[0]+B[1].replace('hedge([[43.3, -203]','hedge([[43.3, -202.6]').replace('[10.4, -203]','[10.4, -202.2]')+A[2]+A[3]
    if n==5: return R(a,(' pt("hamilton", 84.6, -146.6, 0);',''))
    if n==6: return R(a,(' (96, -142),',''))
    if n==7: return R(a,(' (47.6, -121),',''),(' (96, -143),',''))
    if n==8: return R(a,('(62, -148, 24, "American Elm")','(62.5, -148, 30, "London Planetree")'))
    if n==9: return R(a,("(92, -154, 24, 'American Elm')","(91.5, -158.5, 24, 'American Elm')"),(" (66, -143, 26, 'American Elm'),",""),('(76, -147.6, 5.5), ',''))
    raise 1
res('tools/campus_layout.py',lay)
