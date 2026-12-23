import re
def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:110]); return s.replace(a,b)
p='src/meter.h'; s=open(p).read()
print(re.findall(r'.*cull.*',s))
