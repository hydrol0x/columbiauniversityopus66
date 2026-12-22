import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from res import res
B='/home/user/columbiauniversityopus66/'
res(B+'assets/models/sculpture_index.txt', lambda n,a,b: a+b)
def cc(n,a,b):
    if n==0: return '// East side of the upper campus: Fayerweather, Schermerhorn\'s south front, St Paul\'s Chapel, Buell and Philosophy (Avery: b_avery.cpp, Kent: b_kent.cpp),\n'
    return 'void chapelCourt(World& w) { hallWindowProtos(w); fayerweather(w); schermerhorn(w); philosophy(w); chapel(w); buell(w); lowPilasters(w); chapelGrounds(w); }\n'
res(B+'src/area_chapelcourt.cpp', cc)
def ly(n,a,b):
    L=a.split('\n'); ter=[l for l in b.split('\n') if 'terrace between Kent' in l][0]
    return L[0]+'\n'+ter+'\n'+'\n'.join(L[1:])
res(B+'tools/campus_layout.py', ly)
