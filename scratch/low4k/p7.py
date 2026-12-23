S='/tmp/claude-0/s/948675706019/scratchpad/low4k/'
p='tools/blender/b_low.py'; s=open(S+'b_low.clean.py').read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:90],s.count(a)); s=s.replace(a,b)
R('spline([(.10, 0), (.06, .30), (.05, .58), (.01, .82), (-.10, .97), (-.22, .955), (-.265, .85), (-.215, .785)], 3)','spline([(.10, 0), (.05, .30), (.01, .60), (-.05, .84), (-.16, .965), (-.27, .93), (-.30, .83), (-.255, .765)], 3)')
R('(.17, .165, .15, .11, .05)','(.21, .205, .20, .17, .09)'); R('(.13, .10, .065, .045)','(.17, .15, .115, .07)')
R('"low_crest_a": (crest_a, (32, 140, 1e9), dict(ao=.5))','"low_crest_a": (crest_a, (32, 140, 1e9), dict(ao=.10))'); R('three(crest_b), (45, 170, 1e9), dict(ao=.4)','three(crest_b), (45, 170, 1e9), dict(ao=.10)'); R('three(acro_a), (40, 150, 1e9), dict(ao=.5)','three(acro_a), (40, 150, 1e9), dict(ao=.15)')
print(s.count('(14, 7)[l]')); s=s.replace('(14, 7)[l]','(14, 11)[l]')
open(S+'b_low.clean.py','w').write(s)
open(p,'w').write(s.replace('want, shot = args()','want, shot = args(); want += open("/tmp/claude-0/s/948675706019/scratchpad/low4k/want.txt").read().split()  # TMPWANT'))
p='tools/blender/b_low_carving.py'; s=open(p).read()
R('sh = mat(LIME, (232, 229, 230)); b.mat(mat(LIME)); arc','sh = mat(LIME, (247, 246, 251)); b.mat(mat("MARBLE", (238, 242, 255))); arc')
open(p,'w').write(s)
p='src/b_low.cpp'; s=open(p).read()
R('void rowOf(World& w, const Path& p, float z, float pitch, float out, const char* id, Tint t, float sc = 1, float minLen = .6f) { int n','''// carved bands: units set edge to edge from corner to corner on the line where they stand, stretched a little so that they close
void rowFit(World& w, const Path& p, float z, float pitch, float out, const char* id, Tint t, float sc = 1, float minLen = .6f) { int k0 = w.proto(id); if (k0 < 0) return; Path o = inset(p, -out); int n = int(o.p.size()), S = o.closed ? n : n - 1; for (int k = 0; k < S; k++) { vec2 a = o.p[k], b = o.p[(k + 1) % n]; float len = length(b - a); if (len < minLen) continue; vec2 d = (b - a) * (1 / len); int m = std::max(1, int(len / (pitch * sc) + .5f)); float s = len / (m * pitch); for (int i = 0; i < m; i++) { vec2 q = a + d * (len * (i + .5f) / m); w.put(k0, {q.x, q.y, z}, std::atan2(d.y, d.x), 0, 0, z < 67.3f || z > 75 ? aged(t, {q.x, q.y, z}) : t, s); } } }
void rowOf(World& w, const Path& p, float z, float pitch, float out, const char* id, Tint t, float sc = 1, float minLen = .6f) { int n''')
import re
for i in ('low_leaf','low_egg','low_crest_a','low_crest_b'):
    s,n=re.subn(r'rowOf\((w, \w+, [^;"]*"%s")'%i, r'rowFit(\1', s); print(i,n)
R('const Tint TW{246, 240, 232}','const Tint TW{230, 227, 223}')
R('if (in) tone = .80f + .26f * std::fmod(warm * 7.3f, 1.f); for (auto v : c.v) {','for (auto v : c.v) { if (in) { warm = noise2(v.p.x * .42f + 7, v.p.z * .5f); tone = .84f + .22f * noise2(v.p.x * .55f, v.p.z * .7f + 3); }')
R('.55f + .45f * noise2(u * 26, v * .8f))','.36f + .34f * noise2(u * 26, v * .8f))')
R('corners(w, O, zw + 1.92f, .52f, "low_acro_b", {190, 186, 180}, .9f);','corners(w, O, zw + 1.92f, .46f, "low_acro_a", {150, 147, 143}, 1.15f);')
R('corners(w, C, ZR, .42f, "low_acro_a", TD, 1.18f);','corners(w, C, ZR, .42f, "low_acro_a", {150, 147, 144}, 1.18f);')
R('float wet = .10f + .90f * smoothstep(.36f, .70f,','float wet = .28f + .72f * smoothstep(.32f, .66f,')
R(': Tint{158, 162, 160}',': Tint{134, 136, 132}'); R(': Tint{140, 148, 146}',': Tint{112, 117, 113}')
open(p,'w').write(s)
p='src/b_low_walls.h'; s=open(p).read()
R('m.tint = mul(TB, .985f); const std::vector<Prof> pr{{.96f','m.tint = mul(TB, .95f); const std::vector<Prof> pr{{.96f')
R('.24f * k); m.v[v0','.29f * k); m.v[v0'); R('Tint t = mul(TB, 1 - .22f * ink','Tint t = mul(mul(TB, .95f), 1 - .22f * ink')
open(p,'w').write(s)
