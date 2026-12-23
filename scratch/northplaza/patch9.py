R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
N='src/area_northplaza.cpp'; s=open(R+N).read()
i=s.index('    for (float y : {152.05f, 154.3f, 156.35f, 150.45f})'); j=s.index('\n',i)
s=s[:i]+'    for (float y : {150.38f, 152.33f, 154.23f, 156.25f}) loopRail(w, {-27.02f, y, 46.92f}, {-25.78f, y, 47.2f}, .90f);'+s[j:]
a='    for (float y : {157.55f, 159.7f}) rail(w, {-26.0f, y, 46.93f}, {-16.4f, y, 47.19f}, .92f, 1.9f);'; assert s.count(a)==1
s=s.replace(a,'    for (float y : {157.50f, 159.42f}) loopRail(w, {-26.08f, y, 46.92f}, {-16.4f, y, 47.19f}, .90f, 1.2f);')
a='// two risers up to Schapiro\'s terrace between brick piers'; assert s.count(a)==1; k=s.index(a)
new='''}      // the function below is shared with area_uppercampus.cpp
// Handrail of one bent black tube: at both ends it runs a hand's breadth past its last post and curls down and back in an open ring (536, 572, 578).
// Without a pitch it goes over steps, level at both posts and sloping between; with one it follows a ramp, its top worn to the brass
void loopRail(World& w, vec3 a, vec3 b, float h, float pitch) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {}; const vec3 d = normalize(vec3{b.x - a.x, b.y - a.y, 0}), U{0, 0, h}; const float R = .165f; std::vector<vec3> p;
    auto ring = [&](vec3 e, vec3 o, int k) { const float t = (90 - 23.5f * k) * PI / 180; return e + o * (.08f + R * std::cos(t)) + vec3{0, 0, R * std::sin(t) - R}; };
    for (int k = 9; k >= 0; k--) p.push_back(ring(a + U, d * -1.f, k)); if (pitch <= 0) { p.push_back(a + U + d * .08f); p.push_back(b + U - d * .42f); } for (int k = 0; k < 10; k++) p.push_back(ring(b + U, d, k)); m.tube(p, .025f, 8, M_IRON);
    if (pitch > 0) { m.tint = {150, 116, 70}; m.tube({a + U + vec3{0, 0, .0075f}, b + U + vec3{0, 0, .0075f}}, .0195f, 8, M_BRONZE); m.tint = {}; }
    const int n = pitch > 0 ? std::max(1, int(length(b - a) / pitch + .5f)) : 1; for (int k = 0; k <= n; k++) { const vec3 q = mix(a, b, float(k) / n); m.cyl(q - vec3{0, 0, .05f}, q + U, .024f, .024f, 8, M_IRON, false); m.tint = {214, 210, 200}; m.cyl(q, q + vec3{0, 0, .012f}, .055f, .045f, 10, M_CONCRETE); m.tint = {}; }
}
namespace {
'''
s=s[:k]+new+s[k:]
# lamp rings
open(R+N,'w').write(s)
U='src/area_uppercampus.cpp'
sub(U,[
 ('pipeRail(w, {x.x, y, Z(x.x)}, {x.y, y, Z(x.y)}, .92f, M_IRON, 1.0f); }','loopRail(w, {x.x, y, Z(x.x)}, {x.y, y, Z(x.y)}, .92f, 1.0f); }'),
 ('{ pipeRail(w, {26.84f, y, 47.2f}, {28.6f, y, 46.8f}, .92f, M_IRON, 1.8f); pipeRail(w, {30.4f, y, 46.8f}, {32.25f, y, 46.28f}, .92f, M_IRON, 1.9f); }','{ loopRail(w, {26.84f, y, 47.2f}, {28.6f, y, 46.8f}, .92f); loopRail(w, {30.4f, y, 46.8f}, {32.25f, y, 46.28f}, .92f); }'),
 ('// black bar fence between square posts, standing on a coping','}\nvoid loopRail(World& w, vec3 a, vec3 b, float h, float pitch = 0);      // area_northplaza.cpp\nnamespace {\n// black bar fence between square posts, standing on a coping'),
])
sub('tools/campus_layout.py',[('stair((-26.1, 150.2, -24.85, 156.4), "E", "north", "cepsr", "limestone")','stair((-26.66, 150.2, -25.84, 156.4), "E", "north", "cepsr", "limestone")')])
