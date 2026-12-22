import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.argv=['x']; exec(open('/tmp/claude-0/s/948675706019/scratchpad/res.py').read().split("if __name__")[0])
def cc(n,a,b):
    if n==1: return "// East side of the upper campus: St Paul's Chapel, Buell and Philosophy (Avery: b_avery.cpp, Kent: b_kent.cpp, Fayerweather: b_fayerweather.cpp, Schermerhorn: b_schermerhorn.cpp),\n"
    if n==2: return ''
    return a.replace('schermerhorn(w); ','')
res('src/area_chapelcourt.cpp',cc)
res('src/area_uppercampus.cpp',lambda n,a,b:a[a.index('    // open concrete stair'):])
res('src/props.cpp',lambda n,a,b:a.replace('vec2{95, 70}','vec2{73.9f, 75.0f}, vec2{97.0f, 75.1f}'))
res('tests/walks.txt',lambda n,a,b:a+b)
