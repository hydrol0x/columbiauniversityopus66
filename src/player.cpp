// The walker (see player.h): collision, steps, jumps, and what others need to know to show and to hear a person walk.
#include "player.h"
#include "render.h"
#include "robot.h"
#include <unordered_map>
static const Bvh* gCol = nullptr;      // for floorUnder
// what a walker bumps into: the finest shape of a thing that is still cheap (a parked car is a plain body), nothing for what stands on roofs
static int bodyLod(const Proto& P) { int l = P.nlod > 1 ? 1 : 0; if (P.tree) return l; while (l + 1 < P.nlod && P.lod[l].i.size() > 1500 && !P.lod[l + 1].i.empty()) l++; return l; }
void Player::build(World& world) {
    w = &world; World& W = world;
    findRooms();
    // small pieces high up on the walls stop nobody: the highest ground within some metres, and what is tiny and well above it is left out
    const int HX = 336, HY = 396; std::vector<float> top(size_t(HX) * HY, -1e9f), high(top.size()); parallelFor(HY, [&](int j) { for (int i = 0; i < HX; i++) for (float u : {.5f, 2.f, 3.5f}) for (float v : {.5f, 2.f, 3.5f}) top[size_t(j) * HX + i] = std::max(top[size_t(j) * HX + i], W.groundZ(-672 + i * 4 + u, -792 + j * 4 + v)); });
    for (int j = 0; j < HY; j++) for (int i = 0; i < HX; i++) { float z = -1e9f; for (int y = std::max(0, j - 1); y <= std::min(HY - 1, j + 1); y++) for (int x = std::max(0, i - 1); x <= std::min(HX - 1, i + 1); x++) z = std::max(z, top[size_t(y) * HX + x]); high[size_t(j) * HX + i] = z + 10; }
    auto far = [&](vec3 p, vec3 q, vec3 r) { const float z = std::min({p.z, q.z, r.z}); const int i = int((p.x + 672) / 4), j = int((p.y + 792) / 4); return i >= 0 && j >= 0 && i < HX && j < HY && z > high[size_t(j) * HX + i] && dot(q - p, q - p) < 1 && dot(r - p, r - p) < 1; };
    auto aloft = [&](const Inst& in) { return in.p.z > W.groundZ(in.p.x, in.p.y) + 6; };
    std::vector<vec3> v; std::vector<uint32_t> id /* of each triangle: its material */; auto keep = [](vec3 p) { return std::fabs(p.x) < 640 && std::fabs(p.y) < 760; }; auto& m = W.st;
    for (size_t i = 0; i + 2 < m.i.size(); i += 3) { const Vtx &p = m.v[m.i[i]], &q = m.v[m.i[i + 1]], &r = m.v[m.i[i + 2]]; if (p.mat == M_ROADPAINT || (p.ex[1] == 77 && (p.mat == M_IRON || p.mat == M_BRONZE || p.mat == M_VERDIGRIS || p.mat == M_ALU || p.mat == M_CHROME || p.mat == M_PAINT || p.mat == M_SASH)) /* railings: railkit.cpp gives them a plain strip instead */ || !keep(p.p) || p.p.z > 120 || far(p.p, q.p, r.p)) continue; v.push_back(p.p); v.push_back(q.p); v.push_back(r.p); id.push_back(p.mat); }
    for (size_t k = 0; k < W.protos.size(); k++) if (W.protos[k].collide) { auto& P = W.protos[k]; const Mesh& g = P.lod[bodyLod(P)]; for (auto& in : W.inst[k]) if (keep(in.p) && !aloft(in) && !(P.vehicle && (in.ex[0] & 12))) for (size_t n = 0; n < g.i.size(); n++) { uint32_t i = g.i[n]; if (P.tree) { if (n % 3 == 0) { vec3 lo = g.v[g.i[n]].p, hi = lo; for (int e = 1; e < 3; e++) { vec3 q = g.v[g.i[n + e]].p; lo = {std::min(lo.x, q.x), std::min(lo.y, q.y), std::min(lo.z, q.z)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y), std::max(hi.z, q.z)}; } vec3 m = (lo + hi) * (.5f * in.scale); if (lo.z * in.scale > 2.2f || m.x * m.x + m.y * m.y > 1.4f) { n += 2; continue; } } /* only the trunk stops a walker: one ducks under a limb and brushes twigs aside */ const Vtx& t = g.v[i]; vec3 q = t.p * in.scale; float c = std::cos(in.yaw), s = std::sin(in.yaw); v.push_back({in.p.x + q.x * c - q.y * s, in.p.y + q.x * s + q.y * c, in.p.z + q.z}); } else v.push_back(instXf(in, g.v[i])); if (n % 3 == 2) id.push_back(g.v[i].mat); } }
    if (getenv("PASSTIME")) { std::vector<std::pair<size_t, std::string>> top; for (size_t k = 0; k < W.protos.size(); k++) if (W.protos[k].collide) { auto& P = W.protos[k]; const Mesh& g = P.lod[bodyLod(P)]; size_t c = 0; for (auto& in : W.inst[k]) c += keep(in.p) && !aloft(in); top.push_back({c * g.i.size() / 3, P.name + (P.tree ? " (tree)" : "")}); } std::sort(top.rbegin(), top.rend()); fprintf(stderr, "collision: %zu triangles, %zu of them static\n", v.size() / 3, m.i.size() / 3); for (size_t i = 0; i < 25 && i < top.size(); i++) if (top[i].first) fprintf(stderr, "  %9zu %s\n", top[i].first, top[i].second.c_str()); }
    v.insert(v.end(), W.colTri.begin(), W.colTri.end()); id.resize(v.size() / 3, 255); col.build(std::move(v), id, 6); gCol = &col;
}
float Player::floorAt(vec3 p, float up, float down) const { Bvh::Hit h; float best = -1e9f; for (int k = 0; k < 5; k++) { vec3 o{p.x + (k == 1 ? .16f : k == 2 ? -.16f : 0), p.y + (k == 3 ? .16f : k == 4 ? -.16f : 0), p.z + up}; if (col.trace(o, {0, 0, -1}, up + down, h) && std::fabs(h.n.z) > .5f) best = std::max(best, o.z - h.t); } return best; }
float floorUnder(vec3 p, float up, float down) { Bvh::Hit h; return gCol && gCol->trace({p.x, p.y, p.z + up}, {0, 0, -1}, up + down, h) ? p.z + up - h.t : -1e9f; }
float Player::ceilingOver(vec3 p) const { Bvh::Hit h; return col.trace({p.x, p.y, p.z + 1.7f}, {0, 0, 1}, 200, h) ? h.t + 1.7f : 200; }
// The inside of a building behind a door or a pane, empty up to the roof. Porches, arcades and lobbies have a ceiling: the highest, Low's, is 11 m up; no ceiling at all is a yard.
bool Player::shellAt(vec3 p) const { if (!roomAt(p) || (p.x > 233 && p.x < 248 && p.y > -23 && p.y < -15) /* East Campus: an open stair in a tall shaft */) return false; const float c = ceilingOver(p); return c > 12.5f && c < 190; }
vec3 Player::slide(vec3 p, vec3 d) const {            // push a vertical capsule out of walls
    const float R = .30f; vec3 q = p + d; for (int it = 0; it < 4; it++) { bool hit = false; for (float hz : {.73f, 1.1f, 1.55f}) { vec3 c{q.x, q.y, q.z + hz}; vec3 push{0, 0, 0}; float deep = 0; col.query(c - vec3{R, R, R}, c + vec3{R, R, R}, [&](const Bvh::Tri& t) {
        vec3 ab = t.e1, ac = t.e2, ap = c - t.a; float d1 = dot(ab, ap), d2 = dot(ac, ap); vec3 cp; vec3 b = t.a + ab, e = t.a + ac; vec3 bp = c - b, ep = c - e; float d3 = dot(ab, bp), d4 = dot(ac, bp), d5 = dot(ab, ep), d6 = dot(ac, ep), vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
        if (d1 <= 0 && d2 <= 0) cp = t.a; else if (d3 >= 0 && d4 <= d3) cp = b; else if (vc <= 0 && d1 >= 0 && d3 <= 0) cp = t.a + ab * (d1 / (d1 - d3)); else if (d6 >= 0 && d5 <= d6) cp = e; else if (vb <= 0 && d2 >= 0 && d6 <= 0) cp = t.a + ac * (d2 / (d2 - d6)); else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) cp = b + (e - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6))); else { float dn = 1 / (va + vb + vc); cp = t.a + ab * (vb * dn) + ac * (vc * dn); }
        vec3 dv = c - cp; dv.z = 0; vec3 fv = c - cp; float L = length(fv), Lh = length(dv); if (L < R && Lh > 1e-4f) { float dp = R - L; if (dp > deep) { deep = dp; push = dv * (dp / Lh); } } }); if (deep > 0) { q += push; hit = true; } } if (!hit) break; } return q;
}
bool Player::freeAt(vec3 p) const {                    // can one walk off in at least three of eight directions?
    int n = 0; for (int k = 0; k < 8; k++) { vec3 d{std::cos(k * PI / 4) * .1f, std::sin(k * PI / 4) * .1f, 0}, q = p; for (int i = 0; i < 4; i++) { vec3 r = slide(q, d); float g = floorAt(r, .55f, 60); if (g > q.z + .42f) break; r.z = g; q = r; } n += length(vec3{q.x - p.x, q.y - p.y, 0}) > .3f; } return n >= 3;
}
void Player::look(Camera& c) const { c.p = eyeAt; }
void Player::teleport(float x, float y, float yawDeg) { float z = w->groundZ(x, y); s.feet = {x, y, z}; eyeAt = {x, y, z + s.eye}; s.vel = {0, 0, 0}; vz = 0; s.heading = s.view = yawDeg * PI / 180; s.pitch = 0; s.stand = Walker::GROUND; }
void Player::fly(bool on) { s.flying = on; vz = 0; }
void Player::update(const Intent& in, float dt) {
    s.jumped = s.landed = false; s.foot = -1; s.step = 0; s.view = in.yaw; s.pitch = in.pitch; const vec3 was = s.feet; vec3& vel = s.vel; vec3 fw{std::cos(in.yaw), std::sin(in.yaw), 0}, rt{fw.y, -fw.x, 0}, want = fw * in.ahead + rt * in.aside; float l = length(want); if (l > 1) want = want * (1 / l);
    if (s.flying) { const vec3 d = vec3{std::cos(in.pitch) * fw.x, std::cos(in.pitch) * fw.y, std::sin(in.pitch)} * in.ahead + rt * in.aside + vec3{0, 0, in.up}; vel = mix(vel, d * (in.run ? 60.f : 14.f), 1 - std::exp(-dt * 6)); eyeAt += vel * dt; s.feet = eyeAt - vec3{0, 0, s.eye}; return; }
    bool ground = s.onGround(); vel.z = 0; vel = mix(vel, want * (in.run ? 5.2f : 1.9f), 1 - std::exp(-dt * (ground ? 10.f : 1.5f))); vec3 p = s.feet; int n = std::max(1, int(length(vel) * dt / .12f) + 1); if (ground) from = p.z;      // the ground last stood on
    for (int i = 0; i < n; i++) { const vec3 step = vel * (dt / n); vec3 q = slide(p, step); float g = floorAt(q, .55f, 60);
        for (int e = 0; e < 3 && g > -1e8f && (g < from - LEDGE || (shellAt({q.x, q.y, g}) && !shellAt(p))); e++) { if (e == 2) { q = p; g = p.z; break; } q = slide(p, e ? vec3{0, step.y, 0} : vec3{step.x, 0, 0}); g = floorAt(q, .55f, 60); }      // nobody walks or jumps off a ledge into a light well, nor through a door into an empty shell: along the edge instead
        if (ground && g > p.z - .45f && g < p.z + .42f) q.z = g; else if (g > p.z + .42f) q = p; p = q; }
    // wedged between things that stop every step (a hedge and a trunk): after a second of trying, back to the last free place
    { float gone = length(vec3{p.x - was.x, p.y - was.y, 0}), far = length(p - good); tried = l > .1f && ground && gone < .0015f ? tried + dt : 0; if (any && far > 6) any = false;
      if ((!any || far > 1.2f) && ground && gone > .001f && freeAt(p)) { good = p; any = true; }
      if (tried > 1.f) { tried = 0; if (!freeAt(p)) { vec3 to = any ? good : p; for (int k = 0; !any && k < 96; k++) { float r = .5f * (1 + k / 12), t = k * PI / 6; vec3 q{p.x + r * std::cos(t), p.y + r * std::sin(t), p.z}; float g = floorAt(q, .55f, 2); if (g > p.z - 1 && g < p.z + .42f) { q.z = g; if (freeAt(q)) { to = q; break; } } } p = to; eyeAt = {p.x, p.y, p.z + s.eye}; vel = {0, 0, 0}; } } }
    const bool stood = ground; float g = floorAt(p, .55f, 200); if (g < -1e8f) g = w->terrain.at(p.x, p.y);
    if (p.z > g + .02f) { ground = p.z - g < .05f; vz -= 9.81f * dt; p.z += vz * dt; if (p.z <= g) { p.z = g; if (!stood) { s.landed = true; s.landSpeed = -vz; } vz = 0; ground = true; } } else { p.z = g; if (!stood) { s.landed = true; s.landSpeed = std::max(0.f, -vz); } vz = 0; ground = true; }
    if (ground) { if (in.jump && !jumpHeld) { vz = 3.4f; p.z += .03f; ground = false; s.jumped = true; } jumpHeld = in.jump; }
    float v = length(vel); bob += v * dt * (in.run ? 1.05f : 1.35f); s.feet = p; float tz = p.z + s.eye + std::sin(bob * PI * 2 * .72f) * .018f * std::min(1.f, v / 1.9f); eyeAt = {p.x, p.y, std::fabs(tz - eyeAt.z) > 1.2f ? tz : mixf(eyeAt.z, tz, 1 - std::exp(-dt * 14))};
    s.stand = ground ? Walker::GROUND : vz > 0 ? Walker::RISING : Walker::FALLING; s.air = ground ? 0 : s.air + dt; vel.z = ground ? 0 : vz; report(in, was, dt);
}
// what the person and the footsteps are made from
void Player::report(const Intent& in, vec3 was, float dt) {
    const float dx = s.feet.x - was.x, dy = s.feet.y - was.y, gone = std::sqrt(dx * dx + dy * dy); s.speed = dt > 0 && gone < 1 ? gone / dt : 0; s.heading = in.yaw; const float v = s.speed;
    s.jog = smoothstep(1.9f, 2.7f, v); s.sprint = smoothstep(3.6f, 5.2f, v); s.walk = smoothstep(.05f, .5f, v) * (1 - s.jog); s.jog *= 1 - s.sprint;
    if (s.onGround()) { s.stride = 2 * (.36f + .26f * v); const float to = s.phase + (gone < 1 ? gone : 0) / s.stride; if (v > .05f) s.foot = to >= 1 ? 0 : s.phase < .5f && to >= .5f ? 1 : -1; s.phase = to - std::floor(to); if (gone > .001f && gone < 1) { const float dz = s.feet.z - was.z; if (std::fabs(dz) > .03f) s.step = dz; s.slope = mixf(s.slope, dz / gone, 1 - std::exp(-gone * 4)); }
        Bvh::Hit h; if (col.trace({s.feet.x, s.feet.y, s.feet.z + .3f}, {0, 0, -1}, .8f, h)) { if (h.id < M_COUNT) s.mat = int(h.id); s.normal = h.n.z < 0 ? h.n * -1.f : h.n; } }
    if (s.foot >= 0) { s.footfalls++; s.leftFoot = s.foot == 0; } s.ground = s.feet.z; s.sinceLand = s.landed ? 0 : s.sinceLand + dt; s.jumps += s.jumped; s.landings += s.landed;
}
// Every place that can be walked to from (x, y): "x y level" of the cells of a grid of 60 cm, one a line, into a text file. Climbing and jumping do not count.
int reachMap(Player& me, float x, float y, vec2 lo, vec2 hi, const char* file) {
    const float S = .6f; struct C { int x, y; float z; }; std::unordered_map<uint64_t, char> seen; std::vector<C> q; auto key = [](int a, int b, float z) { return uint64_t(uint32_t(a + 4096)) << 32 | uint64_t(uint32_t(b + 4096)) << 8 | uint64_t(uint8_t(int(z / 1.6f))); };
    q.push_back({int(std::round(x / S)), int(std::round(y / S)), me.floorAt({x, y, me.w->groundZ(x, y) + .3f}, .55f, 60)}); seen[key(q[0].x, q[0].y, q[0].z)] = 1;
    for (size_t k = 0; k < q.size(); k++) for (int d = 0; d < 4; d++) { const C c = q[k]; const int nx = c.x + (d == 0) - (d == 1), ny = c.y + (d == 2) - (d == 3); const float X = nx * S, Y = ny * S; if (X < lo.x || X > hi.x || Y < lo.y || Y > hi.y) continue; vec3 p{c.x * S, c.y * S, c.z}; const vec3 v = vec3{X - p.x, Y - p.y, 0} * .25f; bool ok = true;
        for (int i = 0; i < 6 && ok; i++) { const vec3 to{X, Y, p.z}, left = to - p; vec3 r = me.slide(p, length(left) < length(v) ? left : v); const float g = me.floorAt(r, .55f, 60); if (g > p.z + .55f || g < p.z - LEDGE || (me.shellAt({r.x, r.y, g}) && !me.shellAt(p))) ok = false; r.z = g; p = r; }
        if (!ok || std::fabs(p.x - X) > .25f || std::fabs(p.y - Y) > .25f) continue; const uint64_t id = key(nx, ny, p.z); if (seen.count(id)) continue; seen[id] = 1; q.push_back({nx, ny, p.z}); }
    FILE* f = fopen(file, "w"); if (!f) return 1; for (auto& c : q) fprintf(f, "%.1f %.1f %.2f\n", c.x * S, c.y * S, c.z); fclose(f); printf("%zu places of %.0f cm can be walked to\n", q.size(), S * 100); return 0;
}
