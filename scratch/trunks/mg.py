import re
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7e6fca14f9f468f5/'
def go(p,f):
    s=open(R+p).read(); n=[0]
    def rep(m): n[0]+=1; return f(n[0],m.group(1),m.group(2))
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> mrg\n',rep,s,flags=re.S); open(R+p,'w').write(s); print(p,n[0])
def one(s,a,b): assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
def frag(k,a,b):
    if k==1: return one(b,"float disp = m2.y * inv;","float disp = m2.y * inv * (body ? mix(.35, 1., smoothstep(5., 8., dist)) : 1.);")
    return one(b,"bond ? 1. : .45 + .55 * smoothstep(.05, .75, hgt)","bond ? 1. : wood ? (row == BARKSC ? .78 + .22 * smoothstep(.02, .30, hgt) : .62 + .38 * smoothstep(.05, .75, hgt)) : .45 + .55 * smoothstep(.05, .75, hgt)")
go('shaders/gbuffer.frag',frag)
go('src/render.cpp',lambda k,a,b: one(b,"continue; int l = 0; while (l < P.nlod && d > P.dist[l]","continue; int l = sh ? P.shadowLod : 0; while (l < P.nlod && d > P.dist[l]"))
go('src/world.h',lambda k,a,b: one(b,"M_ALMASTONE, M_COUNT","M_ALMASTONE, M_BARK_SHAG, M_BARK_SCALE, M_COUNT"))
def wc(k,a,b):
    bark=[l for l in a.split('\n') if '/* BARK_S' in l]; assert len(bark)==2
    b=one(b,"5.02f, 0}\n","5.02f, 0},\n"+"\n".join(bark)+"\n"); return one(b,".014f, .008f, .0f};",".014f, .008f, .0f, .026f, .0125f};")
go('src/world.cpp',wc)
def up(k,a,b):
    b=one(b,'w.put("tree_cherry" + std::to_string(v), p, yaw, 0, 0, t, s);','for (const char* q : {"tree_cherry", "bole_cherry"}) w.put(q + std::to_string(v), p, yaw, 0, 0, t, s);')
    return one(b,'{"tree_", "twig_", "leaf_", "dry_"}','{"tree_", "bole_", "twig_", "leaf_", "dry_"}')
go('src/area_uppercampus.cpp',up)
def tr(k,a,b):
    i=b.index("    // the strings of December 2026"); x=a+b[i:]
    x=one(x,"const Seg s = s0.level ? shaped(s0, root[me].first < 0 ? nullptr : &G.s[size_t(root[me].first)], root[me].second) : s0;","const Seg& s = s0.level ? drawn[me] : s0;")
    x=one(x,"const Seg s = s0.level && s0.level < 3 ? shaped(s0, root[me].first < 0 ? nullptr : &G.s[size_t(root[me].first)], root[me].second) : s0;","const Seg& s = s0.level && s0.level < 3 ? drawn[me] : s0;")
    x=one(x,"if (!s.level) rr = swell(s, .36f, bumps, turns, p.z, rr);\n                        const vec3 o = p + vec3{std::cos(turns), std::sin(turns), .1f} * (rr + .010f);","const vec3 e{std::cos(turns), std::sin(turns), .1f}; rr = K.reach(int(me), p, normalize(e), rr);\n                        const vec3 o = p + e * (rr + .010f);")
    return x
go('src/trees.cpp',tr)
