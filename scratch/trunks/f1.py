import re,os
exec(open('/tmp/claude-0/s/948675706019/scratchpad/trunks/ed.py').read())
# 1 the maple of the north plaza
p='src/tree_shapes.h'; s=open(p).read(); i=s.index('    {"noP"'); j=s.index('"},',i)+4
s=s[:i]+'    {"noP", -46.4f, 141.9f, "acer", 0.34f, 5.7f, 3.5f, 0.8f, -0.2f, -0.45f,      // the wide maple of many stems on the north plaza, traced at 526, depths by 528\n     "'+open('/tmp/claude-0/s/948675706019/scratchpad/trunks/noP.txt').read()+'"},\n'+s[j:]; open(p,'w').write(s)
# 2 habits
p='src/treegrow.h'; s=open(p).read()
def row(id,**k):
    global s; m=re.search(r'\{"%s", [^\n]*'%id,s); a=m.group(0)
    for old,new in k['r']: assert old in a,(id,old,a); a=a.replace(old,new,1)
    s=s[:m.start()]+a+s[m.end():]
row('cherry',r=[('6.6f, .28f, 1.5f, .34f, 3, 5, 62, 36, 4.0f, 1.2f, .56f, .0f, .50f, .34f, .16f, .10f, .34f, .16f, .10f, .56f, .0019f, .31f, .35f, {150, 128, 120}, {126, 116, 113}','6.6f, .28f, 1.4f, .24f, 2, 8, 70, 24, 4.2f, 1.15f, .56f, .0f, .30f, .16f, .20f, .05f, .27f, .135f, .085f, .60f, .0019f, .46f, .30f, {198, 172, 164}, {158, 124, 122}')])
row('elm',r=[('.50f, .22f, .12f,','.44f, .18f, .10f,'),('.42f, .55f,','.50f, .50f,'),('{62, 55, 55}','{86, 74, 68}')])
row('oak',r=[('.44f, .22f, .13f,','.40f, .18f, .105f,'),('.30f, .45f,','.40f, .45f,'),('{72, 64, 61}','{92, 78, 70}')])
row('locust',r=[('.28f, .50f,','.36f, .50f,'),('{69, 61, 59}','{88, 76, 70}')])
row('old',r=[('.44f, .22f, .13f,','.39f, .18f, .105f,'),('.29f, .60f,','.41f, .52f,'),('{65, 57, 55}','{88, 75, 70}')])
row('young',r=[('.41f, .25f,','.48f, .25f,'),('{74, 65, 63}','{94, 80, 76}')])
row('spread',r=[('.50f, .24f, .14f,','.44f, .20f, .115f,'),('.29f, .55f,','.38f, .50f,'),('{73, 65, 62}','{92, 78, 72}')])
row('front',r=[('.36f, .18f, .105f,','.31f, .15f, .09f,'),('.38f, .30f,','.48f, .28f,'),('{74, 65, 63}','{96, 80, 76}')])
row('crab',r=[('.36f, .28f, {150, 136, 130}, {125, 109, 105}','.46f, .26f, {186, 168, 160}, {150, 122, 116}')])
row('shag',r=[('{65, 57, 55}','{86, 74, 70}')])
row('maple',r=[('.40f, .30f, {146, 143, 141}, {92, 80, 76}','.48f, .30f, {146, 143, 141}, {122, 92, 88}')])
row('acer',r=[('.32f, .18f, .110f,','.27f, .145f, .090f,'),('.46f, .15f, {120, 106, 106}, {128, 112, 114}','.58f, .15f, {184, 162, 156}, {152, 122, 120}')])
row('column',r=[('{140, 128, 120}','{172, 158, 148}')])
# 3 traced limbs grow on until they are thin
a="float on = lv ? room(w.back(), normalize(e + vec3{0, 0, .15f}), h.height) * g.range(.9f, 1.05f) : 0;"; assert a in s
s=s.replace(a,"float on = lv ? std::max(room(w.back(), normalize(e + vec3{0, 0, .15f}), h.height) * g.range(.9f, 1.05f), clampf(q[1] * 24, .7f, 2.6f)) : 0;",1)
a="if (e > 1 && k > 2) { if (lv < 3)"; assert a in s; s=s.replace(a,"if (e > 1 && k > 2 && !way) { if (lv < 3)",1)      # a limb the film shows may leave the outline; it ends in a tip, not in a stump
a="room(p, c, 5.5f) + .3f) *"; assert a in s; s=s.replace(a,"std::max(room(p, c, 5.5f) + .3f, way ? .95f : 0.f)) *",1)
s=s.replace("if (lv < 3) { vec3 in = normalize","if (lv < 3) { vec3 in = normalize",1)
open(p,'w').write(s)
ed('src/trees.cpp',[('if (is("jmaple") || is("dmaple")) return','if (is("jmaple") || is("dmaple") || is("acer")) return'),('twin < (kin("jmaple") && !deep ? 2 : 1); twin++)','twin < (kin("acer") ? 3 : kin("jmaple") && !deep ? 2 : 1); twin++)')])
ed('src/area_revson.cpp',[('float k = g.range(.56f, .62f)','float k = g.range(.92f, 1.02f)'),('std::string n = "front" + std::to_string(c++ % 3)','std::string n = "cherry" + std::to_string(c++ % 3)')])
for p in ('tools/campus_layout.py',): ed(p,[('(91.1, -204.1, 24, "American Elm")','(91.1, -204.1, 19, "American Elm")')])
s=open('assets/world/features.json').read(); m=re.search(r'\[91\.1, ?-204\.1, ?24, ?"American Elm"',s); assert m; s=s[:m.start()]+m.group(0).replace('24','19')+s[m.end():]; open('assets/world/features.json','w').write(s)
