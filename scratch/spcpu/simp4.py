import re
def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p='src/simplify.cpp'; s=open(p).read()
i=s.index('bool Simplifier::alike('); j=s.index('Simplifier::Simplifier(')
s=s[:i]+'''// What a corner knows besides its place: tint, extra bytes, place in the texture, and how far the ends of its face are (edges.cpp, weather.cpp; the code is that of edgeOf() in gbuffer.vert).
static float farOf(uint32_t c) { if (!c) return 1000; const bool in = c > 32767; if (in) c -= 32768; const float d = c < 2 ? 0 : .001f * std::exp2((float(c) - 2) / 2000); return in ? -d - 1e-5f : d; }
static uint64_t farCode(float d) { return d > 900 ? 0 : (d < 0 ? 32768 : 0) + (std::fabs(d) < .0005f ? 1 : uint64_t(clampf(2 + std::log2(std::fabs(d) / .001f) * 2000.f + .5f, 2, 32766))); }
void Simplifier::held(uint32_t i, float o[14]) const { const Vtx& v = vx(i); for (int k = 0; k < 4; k++) { o[k] = v.c[k]; o[k + 4] = v.ex[k]; } o[8] = v.u; o[9] = v.v; const uint64_t e = ends(i); for (int k = 0; k < 4; k++) o[k + 10] = e ? farOf(e >> (16 * k) & 0xffff) : 1000; }
bool Simplifier::alike(uint32_t i, uint32_t j) const {
    const Vtx &a = vx(i), &b = vx(j); if (a.mat != b.mat) return false; for (int k = 0; k < 3; k++) if (std::abs(int(a.c[k]) - b.c[k]) > 6) return false; for (int k = 0; k < 4; k++) if (std::abs(int(a.ex[k]) - b.ex[k]) > 4) return false;
    const uint64_t e = ends(i), f = ends(j); if (e != f) for (int k = 0; k < 4; k++) { const float x = farOf(e >> (16 * k) & 0xffff), y = farOf(f >> (16 * k) & 0xffff); if ((x > 900) != (y > 900) || (x < 0) != (y < 0) || std::fabs(x - y) > .01f + .02f * std::fabs(x)) return false; } return true;
}
// All of it is linear over a face: what the corner w of a face would hold if the face ran on by d. e0, e1: from w to the other two corners a and b.
bool Simplifier::runOn(uint32_t w, uint32_t a, uint32_t b, vec3 e0, vec3 e1, vec3 d, float o[14]) const {
    const double d00 = dot(e0, e0), d01 = dot(e0, e1), d11 = dot(e1, e1), d20 = dot(d, e0), d21 = dot(d, e1), D = d00 * d11 - d01 * d01; held(w, o); if (!(D > 1e-12 && D > 1e-4 * d00 * d11)) return false; const float s = float((d11 * d20 - d01 * d21) / D), r = float((d00 * d21 - d01 * d20) / D);
    float A[14], B[14]; held(a, A); held(b, B); for (int k = 0; k < 14; k++) if (k < 10 || o[k] < 900) o[k] += (A[k] - o[k]) * s + (B[k] - o[k]) * r; return true;
}
// how far two corners are from alike: 1 is one step of a byte, or half a centimetre of distance to an end of the face
static float apart(const float* a, const float* b, float uv) { float m = 0; for (int k = 0; k < 8; k++) m = std::max(m, std::fabs(a[k] - b[k])); for (int k = 10; k < 14; k++) if (a[k] != b[k]) { if ((a[k] > 900) != (b[k] > 900) || (a[k] < -.001f && b[k] > .001f) || (a[k] > .001f && b[k] < -.001f)) return 1e9f; m = std::max(m, std::fabs(a[k] - b[k]) / (.005f + .01f * std::fabs(a[k]))); } return std::fabs(a[8] - b[8]) < uv && std::fabs(a[9] - b[9]) < uv ? m : 1e9f; }
'''+s[j:]
s=rep(s,'const std::function<bool(uint32_t)>& lock) : V(v), mode(m) {','const std::function<bool(uint32_t)>& lock, const uint64_t* ed) : V(v), E(ed), mode(m) {')
s=rep(s,'auto at = [&](uint32_t t, uint32_t p) -> const Vtx& { for (int s = 0; s < 2; s++) if (pid[t * 3 + s] == p) return vx(vid[t * 3 + s]); return vx(vid[t * 3 + 2]); };','auto at = [&](uint32_t t, uint32_t p) { for (int s = 0; s < 2; s++) if (pid[t * 3 + s] == p) return vid[t * 3 + s]; return vid[t * 3 + 2]; };')
s=s.replace('float x[10]','float x[14]')
s=rep(s,'const Vtx& W = vx(w); float x[14]; const bool sure = mode == KIT ? (held(W, x), true) : runOn(W, vx(vid[t * 3 + a]), vx(vid[t * 3 + b]),','float x[14]; const bool sure = mode == KIT ? (held(w, x), true) : runOn(w, vid[t * 3 + a], vid[t * 3 + b],')
s=rep(s,'held(vx(m.to), m.x);','held(m.to, m.x);')
s=rep(s,'auto fits = [&](const Vtx& O) { float h[10]; held(O, h); return O.mat == W.mat','auto fits = [&](uint32_t i) { const Vtx& O = vx(i); float h[14]; held(i, h); return O.mat == W.mat')
s=rep(s,'fits(vx(vid[size_t(o)]))','fits(vid[size_t(o)])')
s=rep(s,'n.u = m.x[8]; n.v = m.x[9]; }','n.u = m.x[8]; n.v = m.x[9]; }')
s=rep(s,'made.push_back(n); } }','made.push_back(n); if (E) { uint64_t e = 0; for (int j = 0; j < 4; j++) e |= farCode(m.x[j + 10]) << (16 * j); madeE.push_back(e); } } }')
s=rep(s,'std::vector<Vtx>& extra, uint32_t base, std::vector<uint32_t>* from) {','std::vector<Vtx>& extra, uint32_t base, std::vector<uint32_t>* from, std::vector<uint64_t>* extraE) {')
s=rep(s,'extra.push_back(made[i & 0x7fffffffu]); }','extra.push_back(made[i & 0x7fffffffu]); if (extraE) extraE->push_back(E ? madeE[i & 0x7fffffffu] : 0); }')
# name clash E (edges) in quadrics
i=s.index('    // edges, to find those that must stay'); j=s.index('    std::vector<std::pair<vec4, float>> seen;'); q=s[i:j]; q=re.sub(r'\bE\b','L',q); s=s[:i]+q+s[j:]
s=s.replace(' if (int(',' if (int(')
s=rep(s,'if (n * 50 < int(before) / 2 || n < 4) break; } if (mode != TREE)','if (n * 50 < int(before) / 2 || n < 4) break; }\n    if (mode != TREE)')
open(p,'w').write(s)
p='src/simplify.h'; s=open(p).read()
s=rep(s,'const std::function<bool(uint32_t)>& lock = nullptr);','const std::function<bool(uint32_t)>& lock = nullptr, const uint64_t* ed = nullptr);')
s=rep(s,'std::vector<uint32_t>* from = nullptr);','std::vector<uint32_t>* from = nullptr, std::vector<uint64_t>* extraE = nullptr);')
s=rep(s,'const Vtx* V; Mode mode; std::vector<Vtx> made;','const Vtx* V; const uint64_t* E; Mode mode; std::vector<Vtx> made; std::vector<uint64_t> madeE;')
s=rep(s,'bool alike(const Vtx& a, const Vtx& b) const; bool runOn(const Vtx& W, const Vtx& A, const Vtx& B, vec3 e0, vec3 e1, vec3 d, float o[10]) const;','uint64_t ends(uint32_t i) const { return !E ? 0 : i & 0x80000000u ? madeE[i & 0x7fffffffu] : E[i]; } void held(uint32_t i, float o[14]) const; bool alike(uint32_t i, uint32_t j) const; bool runOn(uint32_t w, uint32_t a, uint32_t b, vec3 e0, vec3 e1, vec3 d, float o[14]) const;')
s=rep(s,'lock(vertex): must stay where it is','lock(vertex): must stay where it is; ed: distances to the ends of its face (edges.cpp)')
open(p,'w').write(s)
p='src/statics.cpp'; s=open(p).read()
s=rep(s,'int same[Renderer::LEVELS]; std::vector<Vtx> extra; };','int same[Renderer::LEVELS]; std::vector<Vtx> extra; std::vector<uint64_t> extraE; };')
s=rep(s,'placeKey(m.v[i].p)); }); size_t held','placeKey(m.v[i].p)); }, ed.data()); size_t held')
s=rep(s,'0x80000000u, &from);','0x80000000u, &from, &o.extraE);')
s=rep(s,'ed.resize(nv + nx, 0);','for (auto& o : B) ed.insert(ed.end(), o.extraE.begin(), o.extraE.end());')
open(p,'w').write(s)
