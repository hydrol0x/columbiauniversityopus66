import re
H=re.compile(r"<<<<<<< HEAD\n(.*?)\|\|\|\|\|\|\| 91e1f22\n(.*?)=======\n(.*?)>>>>>>> origin/main\n",re.S)
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:90]); return s.replace(a,b)
def res(p,fs):
    s=open(p).read(); hs=H.findall(s); assert len(hs)==len(fs),(p,len(hs)); it=iter(zip(hs,fs))
    def f(m): h,g=next(it); return g(h[0],h[1],h[2])
    s=H.sub(f,s); assert '<<<<<<<' not in s; open(p,'w').write(s)
res('src/world.h',[lambda o,b,t: rep(t,"M_BANK, M_COUNT","M_BANK, M_HEDGE, M_BURLAP, M_COUNT")])
res('src/trees.cpp',[lambda o,b,t: o+t.split('\n')[1]+'\n'])
res('src/world.cpp',[lambda o,b,t: rep(rep(t,"{M_HEX, 1.72f, 1, 0, .9f,","{M_HEX, 1.4245f, 1, 0, .9f,"),"1.75f, 2.15f, 3.6f, 3}","1.98f, 1.97f, 2.30f, 3}")+o.split('\n')[1]+'\n'])
