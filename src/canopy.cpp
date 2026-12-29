// The trees' part in the light under them. All leaves are poured into a net as fine as the light probes; from every probe near a crown 24 rays go out into the upper half of the sky and lose light to the leaves that they meet.
// That lowers the openness of the sky there (vol S), takes from the bounced light what the ground in the shade no longer sends up, and adds the light that comes through the leaves in their own colour: green in June, gold in
// November. It is done when the day changes, on the processor (about 50 ms), and costs nothing while one walks.
#include "tree_walls.h"
#include "render.h"
static const int RAYS = 24;
static vec3 rayAt(int k) { const int ring = k / 8; const float z = (ring + .5f) / 3, a = (k % 8 + ring * .5f) * PI / 4, r = std::sqrt(1 - z * z); return {r * std::cos(a), r * std::sin(a), z}; }
void Canopy::build(const World& w) {
    world = &w; forms.clear(); crowns.clear(); for (size_t k = 0; k < w.protos.size(); k++) {
        const Proto& P = w.protos[k]; if (P.name.rfind("leaf_", 0) != 0 || w.inst[k].empty()) continue; const Mesh& m = P.lod[std::min(1, P.nlod - 1)]; if (m.i.empty()) continue;
        std::map<std::tuple<int, int, int>, std::pair<vec3, float>> at; float R = 1; for (auto& v : m.v) R = std::max(R, std::max(std::fabs(v.p.x), std::fabs(v.p.y))); const float c = clampf(R / 4, .6f, 1.4f);
        for (size_t i = 0; i + 2 < m.i.size(); i += 3) { const vec3 a = m.v[m.i[i]].p, b = m.v[m.i[i + 1]].p, d = m.v[m.i[i + 2]].p, o = (a + b + d) * (1 / 3.f); const float A = length(cross(b - a, d - a)) * .5f * .21f; /* the pictures of boughs cover a fifth of their cards (trees.cpp) */ auto& q = at[{int(std::floor(o.x / c)), int(std::floor(o.y / c)), int(std::floor(o.z / c))}]; q.first += o * A; q.second += A; }
        std::vector<Card> f; for (auto& q : at) f.push_back({q.second.first * (1 / q.second.second), q.second.second}); const int id = int(forms.size()); forms.push_back(std::move(f));
        for (auto& i : w.inst[k]) crowns.push_back({id, i.p, std::cos(i.yaw), std::sin(i.yaw), (1 + i.hw) * i.scale, (1 + upBy(i)) * i.scale, i.ex[0], i.seed, vec3{i.c[0] / 255.f, i.c[1] / 255.f, i.c[2] / 255.f}}); }
}
vec3 leafColour(const Canopy::Crown& c, const Foliage& f) {      // light thrown back and let through, together
    const vec3 green = vec3{.17f, .27f, .055f} * (c.tint * c.tint) * 1.25f; const std::vector<vec4>& T = leafTable(); auto row = [&](int k) { const vec4& q = T[size_t(c.kind) * 5 + size_t(k)]; return vec3{q.x, q.y, q.z}; }; if (c.kind <= 0) return green;
    vec3 a = mix(green, row(0) * 1.0f, f.young * .7f); if (f.turned > 0) { const float t = clampf(f.turned, 0, 1); a = t < .5f ? mix(green, row(1) * .9f, t * 2) : mix(row(1) * .9f, (row(2) + row(3)) * .47f, t * 2 - 1); } if (f.bloom > 0) a = mix(a, row(4) * .9f, f.bloom / std::max(.01f, f.bloom + f.leaf)); return vmin(a, {.9f, .9f, .9f});
}
bool Canopy::fill(Net& n, float day) const {
    const size_t N = size_t(n.nx) * n.ny * n.nz; n.dense.assign(N, 0); n.col.assign(N, {}); n.top.assign(size_t(n.nx) * n.ny, -1); n.low.assign(size_t(n.nx) * n.ny, 1 << 20); bool any = false; const float vol = n.cell.x * n.cell.y * n.cell.z;
    for (auto& c : crowns) {
        if (c.p.x < n.org.x - 15 || c.p.y < n.org.y - 15 || c.p.x > n.org.x + n.nx * n.cell.x + 15 || c.p.y > n.org.y + n.ny * n.cell.y + 15) continue; const Foliage f = foliageOn(c.kind, day, c.seed); const float share = std::max(f.leaf, f.bloom); if (share < .03f) continue; any = true; const vec3 col = leafColour(c, f); const float k = share * c.sx * c.sz * .5f / vol;
        for (auto& q : forms[size_t(c.form)]) { const float x = q.p.x * c.sx, y = q.p.y * c.sx; const int i = int((c.p.x + x * c.cs - y * c.sn - n.org.x) / n.cell.x), j = int((c.p.y + x * c.sn + y * c.cs - n.org.y) / n.cell.y), z = int((c.p.z + q.p.z * c.sz - n.org.z) / n.cell.z); if (i < 0 || j < 0 || z < 0 || i >= n.nx || j >= n.ny || z >= n.nz) continue; const size_t o = (size_t(z) * n.ny + j) * n.nx + i; n.dense[o] += q.area * k; n.col[o] += col * (q.area * k); auto& t = n.top[size_t(j) * n.nx + i]; t = std::max(t, z); auto& l = n.low[size_t(j) * n.nx + i]; l = std::min(l, z); }
    }
    for (size_t i = 0; i < N; i++) if (n.dense[i] > 0) n.col[i] = n.col[i] * (1 / n.dense[i]); return any;
}
void Canopy::keep(int g, const Volume& v) { Base& b = base[g]; if (job.valid()) job.wait(); job = {}; b.nx = v.nx; b.ny = v.ny; b.nz = v.nz; b.org = v.org; b.cell = v.cell; b.S = v.S; ground[g].clear(); shown = -1; bare[g] = true; }
void Canopy::work(float day) {
    const double t0 = nowSeconds();
    // Rows of trees farther off than the fine grid is searched hide the sky low down, where a clear one is brightest: a wall across a lawn from them got three times its traced light. From 26 m on the rays go on through the coarse grid.
    Net wide; int high = -1; { const Base& b = base[1]; wide.nx = b.nx; wide.ny = b.ny; wide.nz = b.nz; wide.org = b.org; wide.cell = b.cell; static const bool nearOnly = getenv("NOTREEMAP"); if (size_t(b.nx) * b.ny * b.nz >= 8 && !nearOnly) { fill(wide, day); for (int t : wide.top) high = std::max(high, t); } }
    std::vector<float> crest(size_t(std::max(0, wide.nx)) * std::max(0, wide.ny), -1e9f); if (high >= 0) for (int j = 0; j < wide.ny; j++) for (int i = 0; i < wide.nx; i++) { const int t = wide.top[size_t(j) * wide.nx + i]; if (t < 0) continue; const float h = wide.org.z + (t + 1) * wide.cell.z; for (int y = std::max(0, j - 8); y <= std::min(wide.ny - 1, j + 8); y++) for (int x = std::max(0, i - 8); x <= std::min(wide.nx - 1, i + 8); x++) { float& c = crest[size_t(y) * wide.nx + x]; c = std::max(c, h); } }      // how high crowns stand within 90 m
    auto crestAt = [&](float x, float y) { const int X = int((x - wide.org.x) / wide.cell.x), Y = int((y - wide.org.y) / wide.cell.y); return high < 0 || X < 0 || Y < 0 || X >= wide.nx || Y >= wide.ny ? -1e9f : crest[size_t(Y) * wide.nx + X]; };
    auto beyond = [&](vec3 p, vec3 d, float t) { const float dt = 8; float sum = 0; if (high >= 0) for (t += dt * .5f; t < 90; t += dt) { const vec3 x = p + d * t; const int X = int((x.x - wide.org.x) / wide.cell.x), Y = int((x.y - wide.org.y) / wide.cell.y), Z = int((x.z - wide.org.z) / wide.cell.z); if (X < 0 || Y < 0 || Z < 0 || X >= wide.nx || Y >= wide.ny || Z > high || Z >= wide.nz) break; sum += wide.dense[(size_t(Z) * wide.ny + Y) * wide.nx + X] * dt; } return sum < .01f ? 1.f : std::exp(-sum); };
    for (int g = 0; g < 2; g++) {
        const Base& b = base[g]; std::vector<uint8_t>&S = made[g].S, &C = made[g].C; S.clear(); C.clear(); made[g].F.clear(); made[g].any = false; if (size_t(b.nx) * b.ny * b.nz < 8) continue; const size_t n = size_t(b.nx) * b.ny * b.nz; Net net; net.nx = b.nx; net.ny = b.ny; net.nz = b.nz; net.org = b.org; net.cell = b.cell; const bool any = fill(net, day); made[g].any = any;
        if (any) {
            const int nx = b.nx, ny = b.ny, nz = b.nz; auto& gz = ground[g]; if (gz.empty()) { gz.resize(size_t(nx) * ny); parallelFor(ny, [&](int j) { for (int i = 0; i < nx; i++) gz[size_t(j) * nx + i] = world->terrain.at(b.org.x + (i + .5f) * b.cell.x, b.org.y + (j + .5f) * b.cell.y); }); }
            const int far = g ? 2 : 13; std::vector<int> top(size_t(nx) * ny, -1); { std::vector<int> t = net.top; for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { int m = -1; for (int k = std::max(0, i - far); k <= std::min(nx - 1, i + far); k++) m = std::max(m, net.top[size_t(j) * nx + k]); t[size_t(j) * nx + i] = m; } for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { int m = -1; for (int k = std::max(0, j - far); k <= std::min(ny - 1, j + far); k++) m = std::max(m, t[size_t(k) * nx + i]); top[size_t(j) * nx + i] = m; } }      // highest leaves within reach
            // Flat ground counts light by how steeply it falls, which a probe's two terms cannot: under a crown they kept 1.4 times the sky of a traced picture, and the baked map of the open sky, which knows no trees, made that 1.7. So the ground gets its own share, along 48 rays spread the way it counts them.
            if (!g) { auto& F = made[0].F; F.assign(size_t(nx) * ny, 255); parallelFor(ny, [&](int j) { for (int i = 0; i < nx; i++) {
                const int hi = top[size_t(j) * nx + i]; const vec3 p{b.org.x + (i + .5f) * b.cell.x, b.org.y + (j + .5f) * b.cell.y, gz[size_t(j) * nx + i] + .3f}; const int z0 = std::max(0, std::min(nz - 1, int((p.z + .7f - b.org.z) / b.cell.z))); const bool away = p.z < crestAt(p.x, p.y); if (hi < z0 && !away) continue;
                const uint8_t* s = &b.S[((size_t(z0) * ny + j) * nx + i) * 4]; const float a0 = s[0] / 255.f; const vec3 a1 = vec3{s[1] / 255.f, s[2] / 255.f, s[3] / 255.f} * 2 - vec3{1, 1, 1}; float all = 0, left = 0;
                for (int k = 0; k < 48; k++) { const float u = (k + .5f) / 48, r = std::sqrt(u), a = k * 2.3999632f; const vec3 d{r * std::cos(a), r * std::sin(a), std::sqrt(1 - u)}; const float see = clampf(a0 + dot(a1, d), .02f, 1), dt = b.cell.x * .8f; float sum = 0;
                    for (float t = dt * .5f; t < 26; t += dt) { const vec3 x = p + d * t; const int X = int((x.x - b.org.x) / b.cell.x), Y = int((x.y - b.org.y) / b.cell.y), Z = int((x.z - b.org.z) / b.cell.z); if (X < 0 || Y < 0 || Z < 0 || X >= nx || Y >= ny || Z >= nz || Z > hi) break; sum += net.dense[(size_t(Z) * ny + Y) * nx + X]; }
                    all += see; left += see * std::exp(-sum * dt) * (away ? beyond(p, d, 26) : 1.f); }
                F[size_t(j) * nx + i] = uint8_t(255 * left / all + .5f); } }); }
            struct Out { float a0 = 1; vec3 a1, glow; float down = 1; }; std::vector<Out> o(n); const float st = b.cell.x * .8f, reach = g ? 40.f : 26.f; vec3 dir[RAYS]; for (int k = 0; k < RAYS; k++) dir[k] = rayAt(k);
            parallelFor(nz, [&](int z) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) {
                const vec3 p{b.org.x + (i + .5f) * b.cell.x, b.org.y + (j + .5f) * b.cell.y, b.org.z + (z + .5f) * b.cell.z}; const bool close = z <= top[size_t(j) * nx + i], away = p.z < crestAt(p.x, p.y) && p.z > gz[size_t(j) * nx + i] - 2; if (!close && !away) continue; const size_t q = (size_t(z) * ny + j) * nx + i; Out& u = o[q]; const float a0 = b.S[q * 4] / 255.f; const vec3 a1 = vec3{b.S[q * 4 + 1] / 255.f, b.S[q * 4 + 2] / 255.f, b.S[q * 4 + 3] / 255.f} * 2 - vec3{1, 1, 1}; float lost = 0, dn = 0; vec3 turn, glow;
                const float dim = .25f * clampf((a0 - .01f) / .03f, 0, 1);      // a probe that sees no sky has a roof over it: the trees on the deck across Amsterdam Avenue shone green through its concrete
                const float room = net.dense[q] > .02f ? .30f : 1.f;      // inside a crown the leaves have their own shading (light.frag)
                for (int k = 0; k < RAYS; k++) {
                    const vec3 d = dir[k]; const float see = clampf(a0 + dot(a1, d), 0, 1); float T = 1; vec3 c; if (close) for (float t = st * .8f; t < reach; t += st) { const vec3 x = p + d * t; const int X = int((x.x - b.org.x) / b.cell.x), Y = int((x.y - b.org.y) / b.cell.y), Z = int((x.z - b.org.z) / b.cell.z); if (X < 0 || Y < 0 || X >= nx || Y >= ny || Z >= nz || Z > top[size_t(j) * nx + i]) break; const size_t r = (size_t(Z) * ny + Y) * nx + X; if (net.dense[r] <= 0) continue; const float e = std::exp(-net.dense[r] * st); c += net.col[r] * (T * (1 - e)); T *= e; if (T < .02f) break; }
                    const float near = T; if (away && T > .02f && see > 0) T *= beyond(p, d, reach); lost += see * (1 - T); turn += d * (see * (1 - T)); glow += c * std::max(see, dim); if (k >= 8) dn += near / 16; }
                u.a0 = lost * room / (2 * RAYS); u.a1 = turn * (3 * room / (2 * RAYS)); u.glow = glow * (room / (2 * RAYS)); u.down = dn; } });
            // the bounce comes off ground and walls a few metres round: how much of that lies under leaves
            std::vector<float> sh(size_t(nx) * ny, 1), s2 = sh; for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { const int z = std::max(0, std::min(nz - 1, int((gz[size_t(j) * nx + i] + 1.5f - b.org.z) / b.cell.z))); if (z <= top[size_t(j) * nx + i]) sh[size_t(j) * nx + i] = o[(size_t(z) * ny + j) * nx + i].down; }
            const int rb = g ? 0 : 2; parallelFor(ny, [&](int j) { for (int i = 0; i < nx; i++) { float a = 0, w = 0; for (int y = -rb; y <= rb; y++) for (int x = -rb; x <= rb; x++) { const int X = i + x, Y = j + y; if (X < 0 || Y < 0 || X >= nx || Y >= ny) continue; const float k = 1.f / (1 + x * x + y * y); a += k * sh[size_t(Y) * nx + X]; w += k; } s2[size_t(j) * nx + i] = a / w; } });
            S = b.S; C.assign(n * 4, 0); parallelFor(nz, [&](int z) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { const size_t q = (size_t(z) * ny + j) * nx + i; const float h = b.org.z + (z + .5f) * b.cell.z - gz[size_t(j) * nx + i], k = 1 - .95f * (1 - s2[size_t(j) * nx + i]) * (1 - smoothstep(5, 18, h)); C[q * 4 + 3] = uint8_t(clampf(k * 255 + .5f, 0, 255)); const Out& u = o[q]; if (u.a0 >= 1) continue; for (int c = 0; c < 3; c++) C[q * 4 + size_t(c)] = uint8_t(std::sqrt(clampf((&u.glow.x)[c], 0, 1)) * 255 + .5f);
                S[q * 4] = uint8_t(clampf(b.S[q * 4] - u.a0 * 255 + .5f, 0, 255)); for (int c = 0; c < 3; c++) S[q * 4 + 1 + size_t(c)] = uint8_t(clampf(b.S[q * 4 + 1 + size_t(c)] - (&u.a1.x)[c] * 127.5f + .5f, 0, 255)); } });
        }
    }
    static const bool say = getenv("CANOPYTIME"); if (say) fprintf(stderr, "shade of the leaves on day %.0f: %.0f ms\n", day, (nowSeconds() - t0) * 1000);
}
void Canopy::send(Renderer& R) {
    for (int g = 0; g < 2; g++) {
        const Base& b = base[g]; const size_t n = size_t(b.nx) * b.ny * b.nz; if (n < 8) continue; const bool any = made[g].any; std::vector<uint8_t>& C = made[g].C; if (!any && bare[g] && tex[g]) continue;
        glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_3D, R.vol[g * 3]); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexSubImage3D(GL_TEXTURE_3D, 0, 0, 0, 0, b.nx, b.ny, b.nz, GL_RGBA, GL_UNSIGNED_BYTE, (any ? made[g].S : b.S).data()); if (!any) { C.assign(n * 4, 0); for (size_t q = 0; q < n; q++) C[q * 4 + 3] = 255; }
        if (tex[g]) glDeleteTextures(1, &tex[g]); glGenTextures(1, &tex[g]); glBindTexture(GL_TEXTURE_3D, tex[g]); glTexImage3D(GL_TEXTURE_3D, 0, GL_RGBA8, b.nx, b.ny, b.nz, 0, GL_RGBA, GL_UNSIGNED_BYTE, C.data()); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_3D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_CLAMP_TO_EDGE);
        if (!g) { auto& F = made[0].F; F.resize(size_t(b.nx) * b.ny, 255); if (floor) glDeleteTextures(1, &floor); glGenTextures(1, &floor); glBindTexture(GL_TEXTURE_2D, floor); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, b.nx, b.ny, 0, GL_RED, GL_UNSIGNED_BYTE, F.data()); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, GL_LINEAR); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); floorR = {b.org.x, b.org.y, 1 / (b.nx * b.cell.x), 1 / (b.ny * b.cell.y)}; std::vector<uint8_t>().swap(F); }
        bare[g] = !any; std::vector<uint8_t>().swap(made[g].S); std::vector<uint8_t>().swap(made[g].C); /* "= {}" would keep their room, twelve megabytes */ }
    R.bounce.renew(); if (R.accum >= 0 || R.still) { R.bounce.step(R, 1000); R.bounce.step(R, 1000); }
}
// Pictures (also those of a walk, for comparing) and the start wait for it; while one walks it is made aside, and the light follows a moment later.
void Canopy::show(Renderer& R, float day) {
    static const bool off = getenv("NOCANOPY"); if (off || !world || crowns.empty()) return;
    if (job.valid()) { if (!R.web && R.accum < 0 && !R.still && job.wait_for(std::chrono::seconds(0)) != std::future_status::ready) return; job.get(); send(R); shown = asked; }
    if (day == shown) return; const bool wait = R.web || shown < 0 || R.accum >= 0 || R.still; asked = day; if (wait) { work(day); send(R); shown = day; } else job = std::async(std::launch::async, [this, day] { work(day); });
}
