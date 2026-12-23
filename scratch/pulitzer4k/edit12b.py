F='src/b_pulitzer.cpp'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
R('vec3 c = mix(vec3{.30f, .33f, .35f}, vec3{.50f, .52f, .51f}, k);','vec3 c = mix(vec3{.27f, .30f, .30f}, vec3{.47f, .49f, .45f}, k);')
R('float r = smoothstep(.16f, .02f, std::min(y - ys, yn - y)) * (.35f + .65f * n(x * 2.1f, y, 77));','float r = std::max(smoothstep(.34f, .04f, yn - y), .6f * smoothstep(.30f, .20f, y - ys)) * (.25f + .75f * n(x * 1.3f, y, 77));')
R('m.box({-mw - .075f, y - .24f, sp + a - .235f}, {mw + .075f, y - .02f, sp + a}, LIM, 8);','m.box({-mw - .065f, y - .17f, sp + a - .15f}, {mw + .065f, y - .02f, sp + a}, LIM, 8); m.box({-mw - .03f, y - .16f, sp + a - .20f}, {mw + .03f, y - .02f, sp + a - .15f}, LIM, 8);')
i=s.index('if (!l) for (float x = -a + .03f; x < a - .02f; x += .055f)'); j=s.index('}      // head mould, two plain faces',i)
s=s[:i]+'if (!l) for (float x = -a + .03f; x < a - .02f; x += .055f) { m.tint = {168, 164, 168}; m.box({x, y - .195f, p0 + .495f}, {x + .030f, y - .15f, p0 + .55f}, M_SASH, 8 | 32); } bd(.555f, .63f, .22f, {128, 120, 124}); bd(.63f, .695f, .27f, {128, 120, 124}); bd(.695f, .745f, .30f, MUL); '+s[j:]
R('p1 = 50.68f - zc','p1 = 50.64f - zc')
R('float h = std::min(half(z), half(z + p * .5f));','float h = half(z + p * .3f) + .02f;')
R('(in ? .105f : .150f) * (1.08f - .20f * t), in ? .036f : .048f, .075f,','(in ? .110f : .160f) * (1.08f - .20f * t), in ? .036f : .050f, .040f,')
R('const float rx = .285f, rz = .455f;','const float rx = .285f, rz = .435f;'); R('const vec3 c{0, .0f, .64f};','const vec3 c{0, .0f, .625f};')
open(F,'w').write(s)
F='src/b_furnald.cpp'; s=open(F).read()
# piers and balustrade at the head of the broad steps: warm brown stone, a lozenge cut into each panel
i=s.index('for (float x : {-94.68f, -77.95f, -73.75f}) {'); j=s.index('boxW(w, {-87.16f, -146.33f',i); t=s[i:j]
t=t.replace('b.tint = G; std::vector<vec2> q{','b.tint = PR; std::vector<vec2> q{'); k=t.rindex('} b.frame({0, 0, 0}); }')
t=t[:k]+'''{ const float zc = (p0 + p1) / 2, u = a - .055f, v = (p1 - p0) / 2 - .035f, y0 = -h + d - .002f, g = .009f; b.tint = {150, 124, 100}; const vec2 L[4] = {{u, 0}, {0, v}, {-u, 0}, {0, -v}}; for (int c = 0; c < 4; c++) { vec2 A = L[c], B = L[(c + 1) & 3], e = normalize(B - A), o{-e.y * g, e.x * g}; b.quad({A.x, y0, zc + A.y}, {B.x, y0, zc + B.y}, {B.x + o.x, y0, zc + B.y + o.y}, {A.x + o.x, y0, zc + A.y + o.y}, M_LIMESTONE); } b.tint = PR; }
              '''+t[k:]
s=s[:i]+'const Tint PR{250, 226, 200}; '+t+s[j:]
i=s.index('{ const float x0 = -77.51f, x1 = -74.19f, y = -145.22f; b.tint = G;'); s=s[:i]+s[i:].replace('b.tint = G;','b.tint = PR;',1)
j=s.index('b.tint = G; b.box({XN + PJ - .05f, -145.36f',i); s=s[:j]+s[j:].replace('b.tint = G;','b.tint = PR;',1)
open(F,'w').write(s)
F='tools/campus_layout.py'; s=open(F).read()
a='    if e["k"] == "strip" and "t" not in e and 72 < e["p"][0] < 119'
assert s.count(a)==1
s=s.replace(a,'    if e["k"] == "strip" and "t" not in e and -95 < e["p"][0] < -72 and -145.5 < e["p"][1] < -136: e["t"] = [236, 240, 238]      # before Journalism: bleached almost white (tour 1898)\n'+a)
open(F,'w').write(s)
import json
F='assets/world/features.json'; s=open(F).read()
for a in ('"p":[-72.725,-136.88,-72.725,-144.5],"w":0.45,"l":1.25,"rows":1','"p":[-94.19,-145.175,-73.0,-145.175],"w":0.45,"l":1.25,"rows":1'):
    print(s.count(a)); s=s.replace(a,a+',"t":[236,240,238]')
open(F,'w').write(s); json.loads(s)
