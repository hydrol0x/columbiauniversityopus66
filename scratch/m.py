import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from res import res
res('tests/walks.txt',lambda n,a,b:a+b)
res('src/area_chapelcourt.cpp',lambda n,a,b:'bool owned(int); '+a.replace('chapel(w);','if (!owned(1084464)) chapel(w);'))
