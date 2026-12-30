// See stroll.h.
#include "stroll.h"
#include <algorithm>
// A slot of ten minutes has five legs: a long one to another part of the campus, then four about there. Everybody's slots begin at another moment.
static const int SLOT = 600, LEGS = 5; static const double PART[LEGS + 1] = {0, 200, 300, 400, 500, 600}; static const float ACC = 1.2f, MOST = 2.f;      // m/s2 in setting off and stopping; m/s of who has far to go
static uint32_t dice(int id, int no, int what) { return hash2(int(hash2(id, no)), what * 7919 + 13); }
static float part(int id, int no, int what) { return float(dice(id, no, what) >> 8) * (1.f / 16777216.f); }
static float turned(float a) { return std::remainder(a, 2 * PI); }
double Stroll::begin(int id, int no) { return double(no / LEGS) * SLOT + PART[no % LEGS] - double(hash2(id, 11) % uint32_t(SLOT)); }
static int legAt(int id, double t) { const double T = t + double(hash2(id, 11) % uint32_t(SLOT)); const int k = int(std::floor(T / SLOT)); const double u = T - double(k) * SLOT; return k * LEGS + (u >= PART[4] ? 4 : u >= PART[3] ? 3 : u >= PART[2] ? 2 : u >= PART[1] ? 1 : 0); }
bool Stroll::open(const Nav& n) {
    // where people meet: Low Plaza, College Walk, before Butler, the paths of South Lawn, the foot of the Low steps, Uris, Avery, Revson Plaza, the chapel, Van Am Quad; the first ones twice as often
    static const float P[][4] = {{-40, 40, -94, -64}, {-100, 100, -111, -98}, {-46, 46, -200, -184}, {-20, 36, 24, 62}, {-64, 64, -182, -113}, {28, 74, 14, 60}, {-34, 34, -66, -50}, {132, 186, -58, 10}, {34, 66, -22, 14}, {60, 104, -190, -140}}; static const int TURN[12] = {0, 4, 3, 1, 5, 2, 0, 7, 1, 8, 6, 9};
    nav = nullptr; spots.clear(); if (n.nodes.empty()) return false; const int home = n.nearest({-.5f, -98, 29}, 30) >= 0 ? n.nearest({-.5f, -98, 29}, 30) : n.nearest({-.5f, -98, 42}, 30); if (home < 0) return false;
    // only where one can really get from the middle of College Walk without crossing a carriageway
    std::vector<uint8_t> in(n.nodes.size()); std::vector<int> q{home}; in[size_t(home)] = 1; for (size_t k = 0; k < q.size(); k++) { const Nav::Node& a = n.nodes[size_t(q[k])]; for (int l = a.first; l < a.first + a.count; l++) { const int b = n.links[size_t(l)].to; if (n.links[size_t(l)].cost > 1e8f) continue; /* closed by a bed: Nav::bar */ const Nav::Node& m = n.nodes[size_t(b)]; if (in[size_t(b)] || m.kind == Nav::CROSS || m.kind == Nav::ROAD || m.p.x < -122 || m.p.x > 215 || m.p.y < -215 || m.p.y > 215) continue; in[size_t(b)] = 1; q.push_back(b); } }
    std::vector<std::vector<int>> all; for (auto& r : P) { std::vector<int> v; for (size_t k = 0; k < n.nodes.size(); k++) { const Nav::Node& a = n.nodes[k]; if (in[k] && a.kind == Nav::PAVED && a.room > 1.3f && a.p.x > r[0] && a.p.x < r[1] && a.p.y > r[2] && a.p.y < r[3]) v.push_back(int(k)); } all.push_back(std::move(v)); }
    for (int t : TURN) if (!all[size_t(t)].empty()) spots.push_back(all[size_t(t)]); if (spots.empty()) return false; nav = &n; return true;
}
// Which node of its place the leg goes to. The four short legs of a slot have a hundred seconds: along the whole of College Walk that is too little, and who had so far to go stood five metres on at once when the leg began. So they go to one that is near the last
int Stroll::spot(int id, int no) const {
    const int k = no / LEGS, n = int(spots.size()); static const int STEP[4] = {1, 5, 7, 11}; int step = STEP[hash2(id, 12) & 3]; if (n != 12) step = 1; const auto& S = spots[size_t((int64_t(hash2(id, 13) >> 4) + int64_t(k) * step) % n)];      // everybody comes round to every place, each in an order of their own
    int to = S[dice(id, no, 1) % uint32_t(S.size())]; if (no % LEGS == 0) return to; const vec3 from = nav->nodes[size_t(spot(id, no - 1))].p; const auto far = [&](int q) { const vec3 d = nav->nodes[size_t(q)].p - from; return length(vec2{d.x, d.y}); };
    for (int j = 1; j < 16 && far(to) > 105; j++) if (const int q = S[dice(id, no, 40 + j) % uint32_t(S.size())]; far(q) < far(to)) to = q; return to;
}
Stroll::Stop Stroll::stop(int id, int no) const {
    Stop s; s.node = spot(id, no); const Nav::Node& a = nav->nodes[size_t(s.node)]; s.p = a.p; s.yaw = part(id, no, 2) * 2 * PI - PI; const float room = std::min(a.room - .6f, 2.2f);
    for (int j = 0; j < 4; j++) { const float r = room * std::sqrt(part(id, no, 3 + j * 2)), t = part(id, no, 4 + j * 2) * 2 * PI; const vec3 q{a.p.x + std::cos(t) * r, a.p.y + std::sin(t) * r, a.p.z}; const Nav::Cell* c = nav->under(q, .4f); if (c && (c->kind == Nav::PAVED) && c->room > 5 && nav->clear(a.p, q, .55f, false)) { s.p = {q.x, q.y, nav->height({q.x, q.y, c->h()})}; break; } }
    return s;
}
int Stroll::first(const Who& w) const {      // the first leg goes to the first stop for which there is time enough, however far away they were left
    const int a = legAt(w.id, w.since); for (int no = a; no < a + 40; no++) { const vec3 d = stop(w.id, no).p - w.from; if (begin(w.id, no + 1) - w.since > 25 + 1.3 * std::sqrt(d.x * d.x + d.y * d.y)) return no; } return a + 40;
}
int Stroll::leg(const Who& w, double t) const { return std::max(legAt(w.id, std::max(t, w.since)), first(w)); }
static vec3 along(const std::vector<vec4>& w, float e, float* slope) {      // a smooth line through the points
    const int n = int(w.size()); if (e <= 0) return {w[0].x, w[0].y, w[0].z}; if (e >= w.back().w) return {w.back().x, w.back().y, w.back().z}; int a = 0, b = n - 1; while (b - a > 1) { const int m = (a + b) / 2; (w[size_t(m)].w <= e ? a : b) = m; }
    const vec4 p = w[size_t(a)], q = w[size_t(b)]; const float h = q.w - p.w, t = (e - p.w) / h, t2 = t * t, t3 = t2 * t; if (slope) { const float f = length(vec2{q.x - p.x, q.y - p.y}); *slope = f > .01f ? (q.z - p.z) / f : 0; }
    const auto go = [&](int k) { const vec4 &c = w[size_t(std::max(0, k - 1))], &d = w[size_t(std::min(n - 1, k + 1))]; return vec2{(d.x - c.x) / (d.w - c.w), (d.y - c.y) / (d.w - c.w)}; }; const vec2 m0 = go(a), m1 = go(b); const float A = 2 * t3 - 3 * t2 + 1, B = (t3 - 2 * t2 + t) * h, C = (t3 - t2) * h;
    return {p.x * A + q.x * (1 - A) + m0.x * B + m1.x * C, p.y * A + q.y * (1 - A) + m0.y * B + m1.y * C, mixf(p.z, q.z, t)};
}
static float facing(const Stroll::Leg& l, float e) { const vec3 f = along(l.way, std::min(e + .5f, l.len), nullptr) - along(l.way, std::max(0.f, e - .5f), nullptr); return std::atan2(f.y, f.x); }
void Stroll::plan(const Who& w, int no, Leg& l) const {
    const Nav& N = *nav; const bool start = no <= first(w); l = {}; l.no = no; l.begin = start ? w.since : begin(w.id, no); l.end = begin(w.id, no + 1); l.b = stop(w.id, no); if (start) { l.a.p = w.from; l.a.yaw = w.heading; l.a.node = -1; } else l.a = stop(w.id, no - 1);
    const auto pose = [&](int k) { const float r = part(w.id, k, 20); return uint8_t(r < .24f ? IDLE : r < .40f ? LEAN : r < .55f ? POCKETS : r < .86f ? PHONE : CALL); }; l.pose = pose(no); l.before = start ? uint8_t(IDLE) : pose(no - 1);
    l.go = l.come = l.begin + (start ? 2.5 : 1); std::vector<vec3> raw;
    if (l.a.node < 0) { const Nav::Cell* c = N.under(l.a.p, 1.2f); if (c) l.a.p.z = c->h(); l.a.node = N.nearest(l.a.p, 60); if (l.a.node >= 0) { const vec3 n = N.nodes[size_t(l.a.node)].p; if (!c && length(n - l.a.p) > 4) l.a.p = n; } }      // left where nobody walks, on a roof or in a room: they come out at the nearest path
    if (l.a.node < 0 || !N.way(l.a.node, l.b.node, raw, 5, dice(w.id, no, 22))) return;
    raw.insert(raw.begin(), l.a.p); raw.push_back(l.b.p); if (raw.size() > 3 && N.clear(raw[0], raw[2], .1f, true)) raw.erase(raw.begin() + 1); if (raw.size() > 3 && N.clear(raw[raw.size() - 3], raw.back(), .1f, true)) raw.erase(raw.end() - 2);      // not back and forth for the sake of the node beside them
    // pulled straight, from corner to corner
    std::vector<vec3> bend{raw[0]}; for (size_t i = 0; i + 1 < raw.size();) { size_t j = std::min(raw.size() - 1, i + 14); for (; j > i + 1; j--) if (length(raw[j] - raw[i]) < 45 && N.clear(raw[i], raw[j], .55f, false)) break; bend.push_back(raw[j]); i = j; }
    // points 40 cm apart, the corners rounded, everybody a little to one side of the middle and more often to the right; where that would lead onto grass or into something, the straight way
    const float D = .4f; std::vector<vec3> q; for (size_t i = 0; i + 1 < bend.size(); i++) { const vec3 a = bend[i], b = bend[i + 1]; const float L = length(vec2{b.x - a.x, b.y - a.y}); const int n = std::max(1, int(L / D + .5f)); for (int k = 0; k < n; k++) q.push_back(mix(a, b, float(k) / n)); } q.push_back(bend.back()); const int n = int(q.size());
    for (int k = 1; k < n; k++) { const Nav::Cell* c = N.under({q[size_t(k)].x, q[size_t(k)].y, q[size_t(k - 1)].z}, .7f); if (!c && k + 1 < n) {      // the straight line between two nodes may cut the corner of something: then round it, by the nearest place where one can stand
            const int i = Nav::ix(q[size_t(k)].x), j = Nav::iy(q[size_t(k)].y); vec3 to = q[size_t(k)]; for (float z : {q[size_t(k - 1)].z, q[size_t(k)].z /* at the foot of a stair the line left it, and whoever came from below climbed after it, a metre under the landing */}) { if (c) break; float best = 1.6f; for (int v = -3; v <= 3; v++) for (int u = -3; u <= 3; u++) for (int e = 0; e < 2; e++) if (const Nav::Cell* d = N.at(i + u, j + v, e)) { if (d->kind == Nav::ROAD || std::fabs(d->h() - z) > .6f) continue; const vec3 p{Nav::X0 + (i + u + .5f) * Nav::C, Nav::Y0 + (j + v + .5f) * Nav::C, d->h()}; const float l = length(vec2{p.x - q[size_t(k)].x, p.y - q[size_t(k)].y}); if (l < best) best = l, to = p, c = d; } } q[size_t(k)] = to; }
        q[size_t(k)].z = c ? N.height({q[size_t(k)].x, q[size_t(k)].y, c->h()}) : q[size_t(k - 1)].z + clampf(q[size_t(k)].z - q[size_t(k - 1)].z, -.25f, .25f); }
    std::vector<vec3> s = q, t; for (int r = 0; r < 6; r++) { t = s; for (int k = 1; k + 1 < n; k++) s[size_t(k)] = (t[size_t(k - 1)] + t[size_t(k)] * 2.f + t[size_t(k + 1)]) * .25f; }
    const float keep = -.25f + .9f * part(w.id, no, 23); std::vector<float> o(static_cast<size_t>(n), 0.f), u; for (int k = 1; k + 1 < n; k++) { const Nav::Cell* c = N.under(s[size_t(k)], .6f); const float e = std::min(k, n - 1 - k) * D; o[size_t(k)] = (c && c->kind != Nav::STAIR ? clampf(c->room / 8.f - .6f, 0, 1) : c ? clampf(c->room / 8.f - .6f, 0, .4f) : 0) * smoothstep(0, 4, e); }
    for (int r = 0; r < 3; r++) { u = o; for (int k = 1; k + 1 < n; k++) o[size_t(k)] = std::min({u[size_t(k - 1)], u[size_t(k)], u[size_t(k + 1)]}); } for (int r = 0; r < 6; r++) { u = o; for (int k = 1; k + 1 < n; k++) o[size_t(k)] = (u[size_t(k - 1)] + 2 * u[size_t(k)] + u[size_t(k + 1)]) * .25f; }
    t = s; for (int k = 1; k + 1 < n; k++) { const vec3 d = t[size_t(k + 1)] - t[size_t(k - 1)]; const float L = std::max(1e-3f, length(vec2{d.x, d.y})), a = o[size_t(k)] * keep; s[size_t(k)] = {t[size_t(k)].x + d.y / L * a, t[size_t(k)].y - d.x / L * a, t[size_t(k)].z}; }
    std::vector<float> f(static_cast<size_t>(n), 1.f); std::vector<uint8_t> lawn(static_cast<size_t>(n)); for (int k = 0; k < n; k++) { const Nav::Cell* c = N.under(q[size_t(k)], .6f); lawn[size_t(k)] = !c || c->kind == Nav::LAWN; } for (int r = 0; r < 3; r++) for (int k = 1; k + 1 < n; k++) if (f[size_t(k)] > 0) { const Nav::Cell* c = N.under(mix(q[size_t(k)], s[size_t(k)], f[size_t(k)]), .6f); if (c && c->kind != Nav::ROAD && c->room > 2 && (c->kind != Nav::LAWN || lawn[size_t(k)])) continue; for (int e = -7; e <= 7; e++) if (k + e >= 0 && k + e < n) f[size_t(k + e)] = std::min(f[size_t(k + e)], std::abs(e) / 7.f); }
    for (int k = 0; k < n; k++) s[size_t(k)] = mix(q[size_t(k)], s[size_t(k)], f[size_t(k)]);
    for (int k = 0; k < n; k = k + 3 >= n && k < n - 1 ? n - 1 : k + 2) { const vec3 p = s[size_t(k)], h{p.x, p.y, k && k + 1 < n ? N.height(p) : p.z}; float at = 0; if (!l.way.empty()) { const vec4 b = l.way.back(); const float f = length(vec2{h.x - b.x, h.y - b.y}); if (f < .02f) continue; at = b.w + f * (1 + 1.1f * std::min(.8f, std::fabs(h.z - b.z) / f)); } l.way.push_back({h.x, h.y, h.z, at}); }
    // how fast: as they like it, or faster when the time would not do; and if even that is too slow (they were left at the end of the world) they begin part of the way in
    l.len = l.way.back().w; const float like = 1.2f + .3f * part(w.id, 0, 24), spare = float(l.end - l.go) - l.len / like - 12; if (!start && spare > 0) l.go += double(part(w.id, no, 21) * std::min(28.f, spare * .6f)); const float time = float(l.end - l.go) - 3; float v = like; if (l.len / v + v / ACC > time) { const float q2 = time * time - 4 * l.len / ACC; v = q2 > 0 ? (time - std::sqrt(q2)) * ACC / 2 : MOST; if (v >= MOST) { v = MOST; l.skip = std::max(0.f, l.len - v * (time - v / ACC)); } }
    const float L = l.len - l.skip; if (L < v * v / ACC) v = std::sqrt(std::max(1e-4f, L * ACC)); l.v = v; l.come = l.go + double(L / v + v / ACC); if (l.way.size() > 1) l.in = turned(l.a.yaw - facing(l, l.skip)), l.out = turned(l.b.yaw - facing(l, l.len));
}
Stroll::At Stroll::at(const Leg& l, double t) const {
    At o; o.yaw = l.b.yaw; o.p = l.b.p; o.pose = l.pose; if (l.way.size() < 2 || t > l.come + 1.5) { o.rest = float(std::max(0., t - l.come)); o.left = float(l.end - t); return o; }
    const float T = float(t - l.go), all = float(l.come - l.go), up = l.v / ACC; float e, v; if (T <= 0) e = v = 0; else if (T >= all) e = l.len - l.skip, v = 0; else if (T < up) v = ACC * T, e = v * T / 2; else if (T > all - up) v = ACC * (all - T), e = l.len - l.skip - v * (all - T) / 2; else v = l.v, e = l.v * (T - up / 2); e += l.skip;
    float slope = 0; o.p = along(l.way, e, &slope); const float way = facing(l, e); o.v = v / (1 + 1.1f * std::min(.8f, std::fabs(slope))); o.slope = slope;
    o.yaw = turned(way + l.in * (1 - smoothstep(-.5f, .9f, T)) + l.out * smoothstep(-.2f, 1.4f, T - all));
    o.rest = T <= 0 ? 60.f : T >= all ? T - all : -1; o.pose = T <= 0 ? l.before : l.pose; o.left = T <= 0 ? -T : float(l.end - t); return o;
}
