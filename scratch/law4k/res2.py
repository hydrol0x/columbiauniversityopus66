import re
def blocks(p,fn):
    s=open(p).read(); n=[0]
    def f(m): n[0]+=1; return fn(n[0],m.group(1),m.group(2))
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> mrg\n',f,s,flags=re.S); open(p,'w').write(s); print(p,n[0],'blocks')
def one(b,k,v): assert b.count(k)==1,k; return b.replace(k,v)
def rev(i,a,b):
    if i==1: return one(b,'P(157, -89.6f, 208.6f, -80, "tanpaver");','P(148.5f, -89.7f, 208.7f, -77.4f, nullptr); P(191.0f, -77.5f, 208.7f, -67.4f, nullptr);      // the Law School and its wing on 116th Street')
    if i==2: return one(b,'V(Wx, S), V(148.7f, S), V(148.7f, -77.2f)});','V(Wx, S), V(148.4f, S)});')
    return a[:a.index('\n')].rstrip()+' }\n'
blocks('src/area_revson.cpp',rev)
blocks('src/world.cpp',lambda i,a,b: one(b,'      /* walls of its own: b_eastcampus.cpp */',' if (a.z > 47.9f && a.x > 148.4f && a.x < 208.9f && a.y > -90.2f && a.y < -28.7f && (a.x > 208.4f || a.y < -67)) continue;      /* walls of their own: b_eastcampus.cpp, b_law.cpp */'))
blocks('tests/walks.txt',lambda i,a,b:a+b)
