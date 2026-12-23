import re
F='shaders/facade.glsl'; s=open(F).read()
def pick(m):
    a,b=m.group(1),m.group(2); return b
s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',pick,s,flags=re.S)
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:100]); s=s.replace(a,b)
R('coat == 17 || coat == 18 ||','coat == 17 || coat == 18 || coat == 20 || coat == 21 ||'); R('room = coat != 12 && coat != 14 && coat != 15 &&','room = coat != 12 && coat != 14 && coat != 15 && coat != 16 &&')
R('13: green tinted glass (Schapiro)','13: green tinted glass (Schapiro); 21, 16: a dark room, a drawn blind behind old greenish panes (Pulitzer, Furnald), 20: strong blue-green mirror (the link between them)')
R('if (coat == 14 || coat == 15) c = vIC','if (coat > 13 && coat < 17) c = vIC')
R('if (coat > 13 && coat < 20) { alb = coat == 15','if (coat > 13 && coat < 22) { alb = coat == 20 ? vec3(.105, .200, .245) : coat == 21 || coat == 16 ? vec3(.066, .096, .100) : coat == 15')
open(F,'w').write(s)
F='src/b_furnald.cpp'; s=open(F).read()
s=s.replace('gp(0, std::max(0.f, zs), 0, 13); gp(','gp(0, std::max(0.f, zs), 0, 21); gp(').replace('.034f, 13);','.034f, 21);').replace('v == 0 ? 20 : v == 1 ? 13 : 16)','v == 0 ? 20 : v == 1 ? 21 : 16)').replace('uint8_t(v ? 16 : 13)','uint8_t(v ? 16 : 21)').replace('20 blue-green mirror, 13 dark room','20 blue-green mirror, 21 dark room')
print(re.findall(r'.{30}\b13\b.{20}',s)); open(F,'w').write(s)
F='src/b_pulitzer.cpp'; s=open(F).read(); print(re.findall(r'.{40}\b13\b.{30}',s)); print(re.findall(r'.{60}v\.c\[0\] < 20.{60}',s))
