// What stands in the light of the lamps at night: posts, trees, walls, benches throw shadows, and no lamp shines through a building.
// While no sun is up its four shadow maps (light.frag, uSM) lie idle; they then hold the surroundings of the lamps nearest to the eye, six square pictures each, like the faces of a die: ten lamps with 256 texels a side in the first map,
// 42 with 128 in each of the other three. A lamp keeps its place while one walks about, and only what is new is drawn, a lamp or two a frame. shaders/lamps.glsl reads them.
#include "inside.h"
#include "kept.h"
#include "render.h"
#include "lists.h"
#include "traffic.h"
#include <algorithm>
#include <cstring>
static const int BIG = 10, SMALL = 42 * 3, SETS = BIG + SMALL; static const float NEAR = .36f, WIDE = 1.06f;      // near enough to leave out the lantern itself; a rim round each face for soft edges
static float reachOf(const Light& l) { return l.lumens >= 1500 ? l.radius * 1.5f : l.radius; }      // a lamp of 2600 lumens still gives a lux at 15 m
// Two more kinds than world.h names, for lamps that the free clock wants otherwise than the two fixed looks, which must stay as they are: 6 as 1 but two thirds as strong, 7 as 2 but whiter (lamps.glsl).
static int lampKind(const Light& l) { return l.kind ? l.kind : l.lumens >= 9000 ? 2 : 1; }
void Renderer::freeLamps() { if (shade.owner.empty()) return; shade.owner.clear(); shade.set.assign(shade.set.size(), -1); shade.sent = false; }
void Renderer::placeLamps(const Camera& cam) {
    static const bool off = getenv("NOLAMPSHADE") != nullptr; const auto& L = world->lights; if (off || L.empty()) return; auto& S = shade; const bool all = accum >= 0; const float key = dayShown + (festoon() ? 1000.f : 0.f) + crowns * 2000.f;
    if (S.owner.empty() || S.set.size() != L.size()) { S.owner.assign(SETS, -1); S.set.assign(L.size(), -1); S.born.assign(L.size(), 0.f); S.stale.assign(SETS, 0); S.sent = false; } if (key != S.key) { S.key = key; std::fill(S.stale.begin(), S.stale.end(), uint8_t(1)); }
    // the lamps in the order of their nearness, those one looks at before those behind
    static std::vector<std::pair<float, int>> q; q.clear(); const vec3 f = cam.dir(); for (size_t k = 0; k < L.size(); k++) { auto& l = L[k]; if (l.from > F.hour.x || l.lumens <= 0) continue; const vec3 d = l.p - cam.p; const float D = length(d); if (D > 420) continue; float r = std::max(0.f, D - l.radius * .5f); if (dot(d, f) < -l.radius) r = r * 1.5f + 4; if (S.set[k] >= 0) r *= .85f; if (S.set[k] >= 0 && S.set[k] < BIG) r *= .8f; q.push_back({r, int(k)}); }
    const size_t n = std::min<size_t>(q.size(), SETS); std::partial_sort(q.begin(), q.begin() + long(n), q.end()); static std::vector<int> rank; rank.assign(L.size(), 1 << 20); for (size_t k = 0; k < n; k++) rank[size_t(q[k].second)] = int(k);
    int made = 0; auto draw = [&](int lamp, int set) { made++;
        const Light& l = L[size_t(lamp)]; const bool big = set < BIG; const int R = shadowSize / (big ? 8 : 16), row = shadowSize / R, first = (big ? set : (set - BIG) % 42) * 6, map = big ? 0 : 1 + (set - BIG) / 42; const float far_ = reachOf(l) + 1;
        for (int c = 0; c < 6; c++) {
            const float s = c & 1 ? -1.f : 1.f; const vec3 d = c < 2 ? vec3{s, 0, 0} : c < 4 ? vec3{0, s, 0} : vec3{0, 0, s}, up = c < 4 ? vec3{0, 0, 1} : vec3{0, 1, 0}; const int t = first + c;
            if (casts.size() == nCast) casts.emplace_back(); auto& k = casts[nCast++]; k.map = k.layer = map; k.lamp = lamp; k.ready = k.moves = k.squares = k.turned = k.adds = false; k.part = perspective(2 * std::atan(WIDE), 1, NEAR, far_) * lookDir(l.p, d, up); k.w = k.h = R; k.x = k.vx = t % row * R; k.y = k.vy = t / row * R;
        } S.stale[size_t(set)] = 0; shKey = -1; };      // the sun finds its maps spoilt
    auto place = [&](int lamp, int lo, int hi) {      // a set for this lamp: a free one, or that of the lamp that needs it least
        int best = -1, worst = -1; for (int s = lo; s < hi; s++) { const int o = S.owner[size_t(s)]; if (o < 0) { best = s; break; } const int r = rank[size_t(o)]; if (r > worst && r >= (hi == BIG ? BIG : SETS)) worst = r, best = s; }
        if (best < 0) return false; const int o = S.owner[size_t(best)], was = S.set[size_t(lamp)]; if (o >= 0) S.set[size_t(o)] = -1, S.born[size_t(o)] = 0; if (was >= 0) S.owner[size_t(was)] = -1; else S.born[size_t(lamp)] = all ? 1.f : .01f; S.owner[size_t(best)] = lamp; S.set[size_t(lamp)] = best; draw(lamp, best); S.sent = false; return true; };
    int left = all ? 1 << 20 : 1; for (size_t k = 0; !all && k < std::min<size_t>(n, BIG) && left < 2; k++) if (S.set[size_t(q[k].second)] < 0) left = 2;      // one a frame, two while a near one is missing
    for (size_t k = 0; k < n && left > 0; k++) { const int lamp = q[k].second, s = S.set[size_t(lamp)]; if (k < size_t(BIG) && s >= BIG) { if (place(lamp, 0, BIG)) left--; } else if (s < 0) { if ((k < size_t(BIG) && place(lamp, 0, BIG)) || place(lamp, BIG, SETS)) left--; } else if (S.stale[size_t(s)]) { draw(lamp, s); left--; } }
    static const bool tell = getenv("LAMPSTAT") != nullptr; if (tell && !all) { static int frames = 0, sum = 0, quiet = 0; sum += made; quiet += !made; if (++frames % 120 == 0) { fprintf(stderr, "lamp pictures: %d lamps drawn in 120 frames, nothing in %d of them\n", sum, quiet); sum = quiet = 0; } }
    for (size_t k = 0; k < L.size(); k++) if (S.set[k] >= 0 && S.born[k] < 1) { S.born[k] = std::min(1.f, S.born[k] + .04f); S.sent = false; }
}
void Renderer::lampsAnew(vec3 lo, vec3 hi) {      // other walls stand there now: the lamps whose light reaches them are drawn again, by turns
    auto& S = shade; for (size_t s = 0; s < S.owner.size() && s < S.stale.size(); s++) if (S.owner[s] >= 0) { const Light& l = world->lights[size_t(S.owner[s])]; if (boxDist(l.p, lo, hi) < reachOf(l) + 1) S.stale[s] = 1; } }
void Renderer::sendLamps() {      // third column of the table of lamps: where its pictures lie, how far they have faded in, which way it shines, how wide it is
    if (shade.sent || !texLights || !world || world->lights.empty()) return; shade.sent = true; const auto& L = world->lights; std::vector<float> t(L.size() * 4);
    for (size_t k = 0; k < L.size(); k++) { const int s = k < shade.set.size() ? shade.set[k] : -1; t[k * 4] = s < 0 ? 0.f : float(s < BIG ? s * 6 : (1 + (s - BIG) / 42) * 1024 + (s - BIG) % 42 * 6); t[k * 4 + 1] = s < 0 ? 0.f : shade.born[k]; t[k * 4 + 2] = float(lampKind(L[k])) + L[k].tone * .4f; t[k * 4 + 3] = reachOf(L[k]); }
    glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, texLights); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glTexSubImage2D(GL_TEXTURE_2D, 0, 2, 0, 1, int(L.size()), GL_RGBA, GL_FLOAT, t.data());
}
// Which lamps light each patch of 8 m: the sixteen that give it most. Those that stand behind a building do not count; the light would have to pass through it.
void Renderer::lampGrid(const World& w) {
    const int GX = 160, GY = 200; const float cs = 8; const vec2 o{-500, -900}; std::vector<uint16_t> a; std::vector<float> lt; const double t0 = nowSeconds();
    kept::part("lamps", [&] { a.assign(size_t(GX) * GY * 8, 0); lt.assign(std::max<size_t>(1, w.lights.size()) * 12, 0); std::vector<std::vector<std::pair<float, int>>> cell(size_t(GX) * GY);
    for (size_t k = 0; k < w.lights.size(); k++) { auto& l = w.lights[k]; float q[8] = {l.p.x, l.p.y, l.p.z, l.radius, l.color.x * l.lumens, l.color.y * l.lumens, l.color.z * l.lumens, l.from}; memcpy(&lt[k * 12], q, 32); }
    std::vector<std::vector<std::pair<int, float>>> hits(w.lights.size()); parallelFor(int(w.lights.size()), [&](int k) { Light l = w.lights[size_t(k)]; l.radius = reachOf(l); const int x0 = std::max(0, int((l.p.x - l.radius - o.x) / cs)), x1 = std::min(GX - 1, int((l.p.x + l.radius - o.x) / cs)), y0 = std::max(0, int((l.p.y - l.radius - o.y) / cs)), y1 = std::min(GY - 1, int((l.p.y + l.radius - o.y) / cs));
        for (int j = y0; j <= y1; j++) for (int i = x0; i <= x1; i++) { const vec2 c{o.x + (i + .5f) * cs, o.y + (j + .5f) * cs}; const float dx = std::max(0.f, std::fabs(l.p.x - c.x) - cs / 2), dy = std::max(0.f, std::fabs(l.p.y - c.y) - cs / 2), d2 = dx * dx + dy * dy; if (d2 > l.radius * l.radius) continue;
            bool open = d2 < 1; for (int c5 = 0; c5 < 9 && !open; c5++) { const vec2 to{c.x + (c5 % 3 - 1) * cs * .48f, c.y + (c5 / 3 - 1) * cs * .48f}; const float len = length(to - vec2{l.p.x, l.p.y}); bool shut = false; for (float s = 1.2f; s < len - 1.2f && !shut; s += 1.1f) { const vec2 p{l.p.x + (to.x - l.p.x) * s / len, l.p.y + (to.y - l.p.y) * s / len}; shut = roofAt(p, -1) > l.p.z + 1 && !overDeck(p.x, p.y); } open = !shut; }
            if (!open) continue; float wd = 1 - d2 * d2 / std::pow(l.radius, 4.f); hits[size_t(k)].push_back({j * GX + i, l.lumens * wd * wd / (d2 + 6)}); } });
    for (size_t k = 0; k < hits.size(); k++) for (auto& h : hits[k]) cell[size_t(h.first)].push_back({-h.second, int(k)}); const size_t room = getenv("LAMPS8") ? 8 : 16 /* LAMPS8: as it was, to compare the time */; size_t full = 0, most = 0; std::vector<uint16_t> more(a.size());      // the ninth to the sixteenth: a street lamp left out of one patch and not of the next draws a line across everything between them
    for (int j = 0; j < GY; j++) for (int i = 0; i < GX; i++) { auto& n = cell[size_t(j) * GX + i]; std::sort(n.begin(), n.end()); full += n.size() > 8; most = std::max(most, n.size()); for (size_t k = 0; k < std::min(room, n.size()); k++) (k < 8 ? a : more)[size_t(j * GX * 2 + i + (k % 8 < 4 ? 0 : GX)) * 4 + k % 4] = uint16_t(n[k].second + 1); }
    if (const char* e = getenv("LAMPCELL")) { float x = 0, y = 0; if (sscanf(e, "%f %f", &x, &y) == 2) for (int d = -1; d <= 0; d++) { const int i = int((x - o.x) / cs) + d, j2 = int((y - o.y) / cs); auto& n = cell[size_t(j2) * GX + size_t(i)]; fprintf(stderr, "lamps of the patch x %.0f to %.0f, y %.0f to %.0f: %zu\n", o.x + i * cs, o.x + (i + 1) * cs, o.y + j2 * cs, o.y + (j2 + 1) * cs, n.size()); for (auto& q : n) { auto& l = w.lights[size_t(q.second)]; fprintf(stderr, "  %5d at %7.1f %7.1f %5.1f  %6.0f lm reach %4.1f  weight %.2f\n", q.second, l.p.x, l.p.y, l.p.z, l.lumens, reachOf(l), -q.first); } } }      // LAMPCELL="x y": what lights the two patches on either side of x
    // Light of the lamps beyond the reach of those lists, up to 130 m away, where no building stands between: how much passes a point 2 m over the ground, how much of it falls on level ground, from which side the most, how high the ground lies.
    std::vector<uint16_t> far(size_t(GX) * GY * 4); { const int FX = GX * 4, FY = GY * 4; std::vector<uint8_t> solid(size_t(FX) * FY); parallelFor(FY, [&](int j) { for (int i = 0; i < FX; i++) { const vec2 p{o.x + (i + .5f) * 2, o.y + (j + .5f) * 2}; solid[size_t(j) * FX + i] = roofAt(p, -1) > -1e8f && !overDeck(p.x, p.y); } });
        parallelFor(GY, [&](int j) { for (int i = 0; i < GX; i++) { const vec2 c{o.x + (i + .5f) * cs, o.y + (j + .5f) * cs}; const float gz = w.groundZ(c.x, c.y); float S = 0, H = 0; vec2 V{0, 0};
            for (auto& l : w.lights) { if (l.lumens < 700) continue; const vec2 d{l.p.x - c.x, l.p.y - c.y}; const float D = length(d), R = reachOf(l); if (D > 130 || D < R * .55f || std::fabs(l.p.z - gz) > 12) continue; int hit = 0; const int n = int(D / 2); for (int s = 1; s < n && hit < 2; s++) { const float t = float(s) / n; const int x = int((c.x + d.x * t - o.x) / 2), y = int((c.y + d.y * t - o.y) / 2); if (x >= 0 && y >= 0 && x < FX && y < FY) hit += solid[size_t(y) * FX + x]; } if (hit > 1) continue;
                const float near = clampf((D / R - .55f) / .4f, 0, 1), e = l.lumens / (D * D) * near * (.35f + .65f * std::exp(-D / 60)) /* trees */; S += e; V = V + d * (e / D); H += e * std::max(0.f, l.p.z - gz) / D; }
            uint16_t* q = &far[(size_t(j) * GX + i) * 4]; const float k = S > 0 ? 1 / S : 0; q[0] = uint16_t(std::min(65535.f, S * 256)); q[1] = uint16_t(std::min(65535.f, H * 1024)); q[2] = uint16_t(int(127.5f + 127 * V.x * k) | int(127.5f + 127 * V.y * k) << 8); q[3] = uint16_t(clampf((gz + 100) * 128, 0, 65535)); } }); }
    // the fixed evening of the keys 1 to 9 keeps the lists it was made with: the eight nearest by distance over strength, walls or no walls
    std::vector<uint16_t> was(a.size()); parallelFor(GY, [&](int j) { for (int i = 0; i < GX; i++) { const vec2 c{o.x + (i + .5f) * cs, o.y + (j + .5f) * cs}; std::vector<std::pair<float, int>> n; for (size_t k = 0; k < w.lights.size(); k++) { auto& l = w.lights[k]; if (l.kind > 2 && l.kind < 6) continue; const float dx = std::max(0.f, std::fabs(l.p.x - c.x) - cs / 2), dy = std::max(0.f, std::fabs(l.p.y - c.y) - cs / 2), d = std::sqrt(dx * dx + dy * dy); if (d < l.radius) n.push_back({d / l.lumens, int(k)}); } std::sort(n.begin(), n.end()); for (size_t k = 0; k < std::min<size_t>(8, n.size()); k++) was[size_t(j * GX * 2 + i + (k < 4 ? 0 : GX)) * 4 + k % 4] = uint16_t(n[k].second + 1); } });
    { std::vector<uint16_t> b(a.size() * 3 + far.size()); for (int j = 0; j < GY; j++) { uint16_t* r = &b[size_t(j) * GX * 28]; memcpy(r, &a[size_t(j) * GX * 8], size_t(GX) * 16); memcpy(r + GX * 8, &far[size_t(j) * GX * 4], size_t(GX) * 8); memcpy(r + GX * 12, &was[size_t(j) * GX * 8], size_t(GX) * 16); memcpy(r + GX * 20, &more[size_t(j) * GX * 8], size_t(GX) * 16); } a.swap(b); }
    if (getenv("LAMPSTAT")) fprintf(stderr, "lamps %zu, patches with more than eight %zu, most %zu, %.2f s\n", w.lights.size(), full, most, nowSeconds() - t0);
    }, a, lt);
    auto mk = [&](GLuint& t, GLenum f, int W_, int H_, GLenum ff, GLenum ty, const void* d) { glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, f, W_, H_, 0, ff, ty, d); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST); }; mk(texLights, GL_RGBA32F, 3, int(std::max<size_t>(1, w.lights.size())), GL_RGBA, GL_FLOAT, lt.data()); mk(texLG, GL_RGBA16UI, GX * 7, GY, GL_RGBA_INTEGER, GL_UNSIGNED_SHORT, a.data()); F.grid = {o.x, o.y, 1 / cs, 0};
}
// Head and tail lamps of the vehicles that drive and the light inside buses, straight to the light pass: three vectors each, the one that matters most to the eye first (carLight in shaders/lamps.glsl)
int laterLeft();      // render.cpp: the vehicles themselves cannot be drawn yet
void Renderer::sendCarLamps(Prog& p, vec3 eye) {
    static const bool off = getenv("NOCARLAMPS") != nullptr; vec4 b[48]; int n = 0;
    if (F.misc.z > 0 && F.hour.w > .5f) for (auto& q : inside::spill(*this, eye)) { const float k = 1 / (4 * F.misc.z); b[n * 3] = {q.at.x, q.at.y, q.at.z, 1}; b[n * 3 + 1] = {q.way.x, q.way.y, q.way.z, q.half}; b[n * 3 + 2] = {q.power.x * k, q.power.y * k, q.power.z * k, 10}; n++; }      // out of a door, by the numbers of a tail lamp: strongest straight ahead
    if (!off && !laterLeft() && F.misc.z > 0 && F.hour.w > .5f) for (auto& c : carLamps(eye, 12)) {
        vec3 d = c.d; float lm = c.lm; if (c.kind == 2) lm *= .35f;      // so much gets out through the panes
        b[n * 3] = {c.p.x, c.p.y, c.p.z, float(c.kind)}; b[n * 3 + 1] = {d.x, d.y, d.z, c.half}; b[n * 3 + 2] = {c.c.x * lm, c.c.y * lm, c.c.z * lm, c.kind == 0 ? 40.f : c.kind == 1 ? 9.f : 13.f}; n++; }
    glUniform1i(p.u("uBeams"), n); if (n) glUniform4fv(p.u("uBeam"), n * 3, &b[0].x);
}
