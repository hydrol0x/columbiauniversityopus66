p='src/b_noco.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:90]); assert n==0 or s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R("ALU{204, 204, 202}","ALU{227, 228, 227}"); R("GRAN{216, 194, 181}","GRAN{186, 177, 162}"); R("MUL{228, 232, 231}","MUL{238, 242, 241}")
R("{.34f, 5.48f}, {0, -1, 0}, 92, 170, 170, 0, 0, false)","{.34f, 5.48f}, {0, -1, 0}, 56, 130, 130, 0, 0, false)"); R("5.46f, 214, 210);","5.46f, 178, 190);"); R(".072f * m, 250, true);",".072f * m, 196, true);")
R("{0, -1, 0}, 225, 150);","{0, -1, 0}, 150, 110);"); R("blade(z, -.10f, -.03f, .135f * m, 255, false);","blade(z, -.10f, -.03f, .118f * m, 206, false);")
R("g.f() < .45f ? 1.f : g.f() < .5f ? .7f : .12f;","g.f() < .30f ? 1.f : g.f() < .6f ? .6f : .12f;")
open(p,'w').write(s)
