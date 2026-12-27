#include "gear.h"
#include "gl.h"
#include "meter.h"
#include "render.h"
unsigned artProgram(Renderer& R, const char* v, const char* f, const char* d);      // dogbody.cpp
struct GearArt { struct Prog { GLuint id = 0; GLint u(const char* n) const { return glGetUniformLocation(id, n); } }; static Prog build(Renderer& R, const char* d) { return {artProgram(R, "gear.vert", "gear.frag", d)}; } };
namespace gear {
std::vector<Draw> gGear;
Turn about(vec3 k, float a) { k = normalize(k); const float c = std::cos(a), s = std::sin(a); const auto f = [&](vec3 v) { return v * c + cross(k, v) * s + k * (dot(k, v) * (1 - c)); }; return {f({1, 0, 0}), f({0, 1, 0}), f({0, 0, 1})}; }
Turn facing(float yaw, float pitch, float roll) { return about({0, 0, 1}, yaw) * about({0, 1, 0}, -pitch) * about({1, 0, 0}, roll); }
void tidy(Turn& t) { t.x = normalize(t.x); t.y = normalize(t.y - t.x * dot(t.x, t.y)); t.z = cross(t.x, t.y); }
void Kit::tri(vec3 a, vec3 b, vec3 c, vec3 na, vec3 nb, vec3 nc) { const auto put = [&](vec3 p, vec3 n) { v.push_back({at.t * p + at.p, normalize(at.t * n), {skin.c.x, skin.c.y, skin.c.z}, skin.rough, skin.metal, float(skin.kind), float(part)}); }; put(a, na); put(b, nb); put(c, nc); }
void Kit::quad(vec3 a, vec3 b, vec3 c, vec3 d) { const vec3 n = cross(c - a, d - b); tri(a, b, c, n, n, n); tri(a, c, d, n, n, n); }
void Kit::box(vec3 m, vec3 h, float b) {
    b = std::min({b, h.x, h.y, h.z}); const float s[2] = {-1, 1}; const auto P = [&](float x, float y, float z, int on) { return vec3{m.x + x * (h.x - (on == 0 ? 0 : b)), m.y + y * (h.y - (on == 1 ? 0 : b)), m.z + z * (h.z - (on == 2 ? 0 : b))}; };
    for (float q : s) { const auto flip = [&](vec3 a, vec3 c, vec3 d, vec3 e) { q > 0 ? quad(a, c, d, e) : quad(e, d, c, a); }; flip(P(q, -1, -1, 0), P(q, 1, -1, 0), P(q, 1, 1, 0), P(q, -1, 1, 0)); flip(P(-1, q, 1, 1), P(1, q, 1, 1), P(1, q, -1, 1), P(-1, q, -1, 1)); flip(P(-1, -1, q, 2), P(1, -1, q, 2), P(1, 1, q, 2), P(-1, 1, q, 2)); } if (b <= 0) return;
    const auto edge = [&](vec3 a, vec3 c, vec3 d, vec3 e, vec3 out) { dot(cross(c - a, d - a), out) > 0 ? quad(a, c, d, e) : quad(e, d, c, a); };
    for (float x : s) for (float y : s) edge(P(x, y, -1, 0), P(x, y, -1, 1), P(x, y, 1, 1), P(x, y, 1, 0), {x, y, 0}); for (float x : s) for (float z : s) edge(P(x, -1, z, 0), P(x, 1, z, 0), P(x, 1, z, 2), P(x, -1, z, 2), {x, 0, z}); for (float y : s) for (float z : s) edge(P(-1, y, z, 1), P(1, y, z, 1), P(1, y, z, 2), P(-1, y, z, 2), {0, y, z});
    for (float x : s) for (float y : s) for (float z : s) { const vec3 a = P(x, y, z, 0), c = P(x, y, z, 1), d = P(x, y, z, 2), n{x, y, z}; dot(cross(c - a, d - a), n) > 0 ? tri(a, c, d, n, n, n) : tri(a, d, c, n, n, n); }
}
static void across(vec3 d, vec3& u, vec3& w) { u = normalize(cross(d, std::fabs(d.z) < .8f ? vec3{0, 0, 1} : vec3{1, 0, 0})); w = cross(d, u); }
void Kit::rod(vec3 a, vec3 b, float ra, float rb, int n, bool caps) {
    const vec3 d = normalize(b - a); vec3 u, w; across(d, u, w); const float sl = (ra - rb) / std::max(1e-5f, length(b - a));
    for (int k = 0; k < n; k++) { const float t = 2 * PI * k / n, s = 2 * PI * (k + 1) / n; const vec3 p = u * std::cos(t) + w * std::sin(t), q = u * std::cos(s) + w * std::sin(s), np = p + d * sl, nq = q + d * sl; tri(a + p * ra, a + q * ra, b + q * rb, np, nq, nq); tri(a + p * ra, b + q * rb, b + p * rb, np, nq, np); if (caps) { tri(b, b + p * rb, b + q * rb, d, d, d); tri(a, a + q * ra, a + p * ra, d * -1, d * -1, d * -1); } }
}
void Kit::ball(vec3 m, vec3 r, int n) { const auto P = [&](int i, int j) { const float t = PI * i / n, s = 2 * PI * j / (2 * n); return vec3{std::sin(t) * std::cos(s), std::sin(t) * std::sin(s), std::cos(t)}; }; const auto A = [&](vec3 q) { return m + vec3{q.x * r.x, q.y * r.y, q.z * r.z}; }; const auto N = [&](vec3 q) { return vec3{q.x / r.x, q.y / r.y, q.z / r.z}; }; for (int i = 0; i < n; i++) for (int j = 0; j < 2 * n; j++) { const vec3 a = P(i, j), b = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1); if (i + 1 < n) tri(A(a), A(b), A(c), N(a), N(b), N(c)); if (i) tri(A(a), A(c), A(d), N(a), N(c), N(d)); } }
void Kit::tube(const std::vector<vec3>& p, float r, int n) {
    vec3 u, w; std::vector<vec3> ring; std::vector<vec3> nn; const int m = int(p.size()); for (int k = 0; k < m; k++) { const vec3 d = normalize(p[std::min(k + 1, m - 1)] - p[std::max(k - 1, 0)]); if (!k) across(d, u, w); else { u = normalize(u - d * dot(u, d)); w = cross(d, u); } for (int i = 0; i < n; i++) { const float t = 2 * PI * i / n; nn.push_back(u * std::cos(t) + w * std::sin(t)); ring.push_back(p[k] + nn.back() * r); } }
    for (int k = 0; k + 1 < m; k++) for (int i = 0; i < n; i++) { const int a = k * n + i, b = k * n + (i + 1) % n; tri(ring[a], ring[b], ring[b + n], nn[a], nn[b], nn[b + n]); tri(ring[a], ring[b + n], ring[a + n], nn[a], nn[b + n], nn[a + n]); }
    for (int i = 1; i + 1 < n; i++) { const vec3 d0 = p[0] - p[1], d1 = p[m - 1] - p[m - 2]; tri(ring[0], ring[i + 1], ring[i], d0, d0, d0); const int e = (m - 1) * n; tri(ring[e], ring[e + i], ring[e + i + 1], d1, d1, d1); }
}
void Kit::lathe(vec3 a, vec3 axis, std::initializer_list<vec2> rh, int n) {
    const vec3 d = normalize(axis); vec3 u, w; across(d, u, w); const vec2* q = rh.begin(); for (size_t s = 0; s + 1 < rh.size(); s++) { const float dr = q[s + 1].x - q[s].x, dh = q[s + 1].y - q[s].y; for (int k = 0; k < n; k++) { const float t = 2 * PI * k / n, e = 2 * PI * (k + 1) / n; const vec3 p = u * std::cos(t) + w * std::sin(t), r = u * std::cos(e) + w * std::sin(e), np = p * dh - d * dr, nr = r * dh - d * dr, A = a + d * q[s].y, B = a + d * q[s + 1].y; if (q[s].x > 0) tri(A + p * q[s].x, A + r * q[s].x, B + r * q[s + 1].x, np, nr, nr); if (q[s + 1].x > 0) tri(A + p * q[s].x, B + r * q[s + 1].x, B + p * q[s + 1].x, np, nr, np); } }
}
void Kit::plate(const std::vector<vec2>& o, float z0, float z1, float b) {
    const size_t n = o.size(); vec2 m{0, 0}; for (vec2 p : o) m = {m.x + p.x / n, m.y + p.y / n}; const auto in = [&](vec2 p) { const vec2 d{m.x - p.x, m.y - p.y}; const float l = std::max(1e-5f, length(d)); return vec2{p.x + d.x / l * b, p.y + d.y / l * b}; };
    for (size_t k = 0; k < n; k++) { const vec2 p = o[k], q = o[(k + 1) % n], pi = in(p), qi = in(q); quad({p.x, p.y, z0 + b}, {q.x, q.y, z0 + b}, {q.x, q.y, z1 - b}, {p.x, p.y, z1 - b}); if (b > 0) { quad({p.x, p.y, z1 - b}, {q.x, q.y, z1 - b}, {qi.x, qi.y, z1}, {pi.x, pi.y, z1}); quad({pi.x, pi.y, z0}, {qi.x, qi.y, z0}, {q.x, q.y, z0 + b}, {p.x, p.y, z0 + b}); } const vec3 up{0, 0, 1}, dn{0, 0, -1}; tri({m.x, m.y, z1}, {pi.x, pi.y, z1}, {qi.x, qi.y, z1}, up, up, up); tri({m.x, m.y, z0}, {qi.x, qi.y, z0}, {pi.x, pi.y, z0}, dn, dn, dn); }
}
// ---- drawing -------------------------------------------------------------------------
namespace { struct Made { std::function<void(Kit&)> build; int first = 0, count = 0; float r = 0; bool done = false; }; std::vector<Made>& all() { static std::vector<Made> a; return a; } struct { Renderer* R = nullptr; GearArt::Prog p, sh; GLuint vao = 0, buf = 0; int n = 0; std::vector<Kit::Corner> v; } G; }
int model(std::function<void(Kit&)> b) { all().push_back({std::move(b), 0, 0, 0, false}); return int(all().size()) - 1; }
void load(Renderer& r) { G.R = &r; }
static bool ready(Made& m) {
    if (m.done) return true; if (!G.R) return false; if (!G.vao) { G.p = GearArt::build(*G.R, ""); G.sh = GearArt::build(*G.R, "#define SHADOW\n"); glGenVertexArrays(1, &G.vao); glGenBuffers(1, &G.buf); }
    Kit k; m.build(k); m.first = int(G.v.size()); m.count = int(k.v.size()); for (auto& c : k.v) m.r = std::max(m.r, length(c.p)); G.v.insert(G.v.end(), k.v.begin(), k.v.end()); glBindVertexArray(G.vao); glBindBuffer(GL_ARRAY_BUFFER, G.buf); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(G.v.size() * sizeof(Kit::Corner)), G.v.data(), GL_STATIC_DRAW); const int S = sizeof(Kit::Corner), n[4] = {3, 3, 3, 4}; size_t o = 0; for (GLuint a = 0; a < 4; a++) { glEnableVertexAttribArray(a); glVertexAttribPointer(a, n[a], GL_FLOAT, 0, S, (void*)o); o += size_t(n[a]) * 4; } glBindVertexArray(0); return m.done = true;
}
void send(Renderer&) { G.n = int(gGear.size()); for (auto& d : gGear) ready(all()[size_t(d.model)]); }
static void draw(GearArt::Prog& p, const Draw& d) {
    float m[60][4]; for (int w = 0; w < 2; w++) for (int k = 0; k < PARTS; k++) { const Frame& f = w ? d.was : d.now; const Turn& q = w ? d.partWas[k] : d.part[k]; const Turn t = k ? f.t * q : f.t; const vec3 o = k ? f.p + f.t * (d.pivot[k] - q * d.pivot[k] + (w ? d.slidWas[k] : d.slid[k])) : f.p; float (*r)[4] = &m[w * 30 + k * 3]; const float a[3][4] = {{t.x.x, t.y.x, t.z.x, o.x}, {t.x.y, t.y.y, t.z.y, o.y}, {t.x.z, t.y.z, t.z.z, o.z}}; memcpy(r, a, sizeof a); }
    const Made& M = all()[size_t(d.model)]; glUniform4fv(p.u("uM"), 60, m[0]); glUniform2f(p.u("uSpin"), d.spin, d.glow); glDrawArrays(GL_TRIANGLES, M.first, M.count); gMeter.draws++; gMeter.tris += M.count / 3;
}
void see(Renderer& R, const Camera& cam, const vec4 pl[6]) {
    if (!G.n) return; bool any = false; for (int k = 0; k < G.n; k++) { const Draw& d = gGear[size_t(k)]; const float r = all()[size_t(d.model)].r; bool out = length(d.now.p - cam.p) > r * 900; for (int q = 0; q < 6; q++) out |= pl[q].x * d.now.p.x + pl[q].y * d.now.p.y + pl[q].z * d.now.p.z + pl[q].w < -r * length(vec3{pl[q].x, pl[q].y, pl[q].z}); if (out) continue; if (!any) { any = true; glUseProgram(G.p.id); glBindVertexArray(G.vao); glDisable(GL_CULL_FACE); } draw(G.p, d); R.stats[1]++; }
    if (any) { glBindVertexArray(0); glEnable(GL_CULL_FACE); }
}
void cast(Renderer&, const mat4& m, int map) {
    if (!G.n || map > 1) return; bool any = false; for (int k = 0; k < G.n; k++) { const Draw& d = gGear[size_t(k)]; const vec4 q = m * vec4{d.now.p.x, d.now.p.y, d.now.p.z, 1}; if (std::fabs(q.x) > 1.05f || std::fabs(q.y) > 1.05f) continue; if (!any) { any = true; glUseProgram(G.sh.id); glUniformMatrix4fv(G.sh.u("uLVP"), 1, 0, m.m); glBindVertexArray(G.vao); glDisable(GL_CULL_FACE); } draw(G.sh, d); }
    if (any) { glBindVertexArray(0); glEnable(GL_CULL_FACE); }
}
}
