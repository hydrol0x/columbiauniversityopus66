p='src/b_butler_terrace.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
R('bed(-9.55f, 8.80f, -200.98f, yg);','bed(-9.55f, 8.80f, -200.06f, yg); bed(-9.55f, -4.02f, -200.98f, -200.06f); bed(5.47f, 8.80f, -200.98f, -200.06f);')
# film (drone1 at 14 s): the granite is light and a little warm; ours was lilac
R('return Tint{uint8_t(q * r), uint8_t(q * gg), uint8_t(q * b)}; };','return Tint{uint8_t(std::min(255.f, q * r * 1.04f)), uint8_t(std::min(255.f, q * gg * 1.02f)), uint8_t(q * b * .93f)}; };')
R('GR{244, 226, 217}','GR{252, 232, 212}')
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
R('{ alb *= .12; emit *=','{ alb *= .12; rough = .5; emit *='); open(p,'w').write(s)
p='src/b_butler.cpp'; s=open(p).read()
a=s.index('      q.m.tint = {}; const size_t v0 = q.m.v.size(); q.m.quad({c - R1, .30f, zi}'); b=s.index('\n',a)
s=s[:a]+'      w.put("butler_dark", fp(f, c, .30f, (zi + zs + R1) / 2), f.yaw, R1, (zs + R1 - zi) / 2, {}, 1, .37f); }'+s[b:]
# glass kits
k='    for (int s = 0; s < 2; s++) { Kt k[1]; k[0].inst = false; k[0].hall = s ? 140 : 255;'; assert s.count(k)==1
s=s.replace(k,'    { Kt k[1]; k[0].inst = false; k[0].hall = 61; k[0].fc({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, M_GLASS); addKit(w, "butler_dark", k, 1, 900, 0, 0); }      // an unlit room behind the arched windows\n'+k)
# sides: ashlar courses of .60 m, darker and unwashed (1588 to 1606)
R('    butlerTerrace(w); smooth(w, v0);','''    { auto& v = w.st.v; for (size_t k = v0; k < v.size(); k++) if (v[k].mat == L) { const vec3 p = v[k].p, n = unpackN(v[k].n); const bool side = std::fabs(n.x) > .9f && (p.x > XE - .004f && p.x < XE + .004f || p.x < XW + .004f && p.x > XW - .004f) && p.z < ZL + .11f; v[k].ex[3] = side ? 60 : 2; v[k].ex[1] = side ? 40 : v[k].ex[1]; v[k].ex[0] = 128; } }      // smooth, evenly coloured stone; the stains are laid where the films show them. Only the ground storey of the sides shows its courses
    butlerTerrace(w);''')
a=s.index('void smooth(World& w, size_t v0)'); b=s.index('\n',a); s=s[:a]+s[b+1:]
open(p,'w').write(s)
