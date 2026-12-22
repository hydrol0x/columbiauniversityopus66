import re
def res(p,fn):
    s=open(p).read(); s2,n=re.subn(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',lambda m:fn(m.group(1),m.group(2)),s,flags=re.S); print(p,n); open(p,'w').write(s2)
def uc(a,b):
    assert b.count(' if (!owned(1084476)) cepsr(w);')==1 and b.count(' if (!owned(1084474)) mudd(w);')==1
    return b.replace(' if (!owned(1084476)) cepsr(w);','').replace(' if (!owned(1084474)) mudd(w);','')
res('src/area_uppercampus.cpp',uc)
res('src/world.cpp',lambda a,b:b.replace('apseCourtGround(w); w.build','apseCourtGround(w); muddGround(w); w.build'))
res('src/world.h',lambda a,b:a+b); res('tests/walks.txt',lambda a,b:b+a)
