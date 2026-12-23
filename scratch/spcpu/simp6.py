def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p='src/simplify.cpp'; s=open(p).read()
s=rep(s,'/ (.005f + .01f * std::fabs(a[k])))','/ (.003f + .006f * std::fabs(a[k])))'); s=rep(s,'half a centimetre of distance','three millimetres of distance')
s=rep(s,'off + drift[u] > 2.5f','off + drift[u] > 1.8f')
open(p,'w').write(s)
